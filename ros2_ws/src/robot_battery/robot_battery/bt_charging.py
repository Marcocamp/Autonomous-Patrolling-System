import os

from ament_index_python.packages import get_package_share_directory
import py_trees
from py_trees.common import Access, Status
from sensor_msgs.msg import BatteryState
from std_msgs.msg import String
from std_srvs.srv import SetBool
import yaml

from robot_battery.decision_engine import (
    PatrolDecisionEngine,
    load_and_validate_consumption_table,
)


def _publish_state(publisher, text: str):
    """Helper semplice per pubblicare una stringa su un topic std_msgs/String."""
    if publisher is not None:
        msg = String()
        msg.data = str(text)
        publisher.publish(msg)


class BatteryToBB(py_trees.behaviour.Behaviour):
    """Legge /battery_state e aggiorna la Blackboard di py_trees."""

    def __init__(self, name: str = 'BatteryToBB'):
        super().__init__(name)
        self.node = None
        self.sub = None
        self.latest_msg = None

        self.blackboard = self.attach_blackboard_client(name=self.name)
        self.blackboard.register_key(key='battery/percentage', access=Access.WRITE)
        self.blackboard.register_key(key='battery/power_supply_status', access=Access.WRITE)

    def setup(self, **kwargs):
        self.node = kwargs['node']
        self.sub = self.node.create_subscription(
            BatteryState, '/battery_state', self._cb, 10
        )

    def _cb(self, msg: BatteryState):
        self.latest_msg = msg

    def update(self) -> Status:
        if self.latest_msg is None:
            return Status.RUNNING
        self.blackboard.set('battery/percentage', float(self.latest_msg.percentage))
        self.blackboard.set(
            'battery/power_supply_status', int(self.latest_msg.power_supply_status)
        )
        return Status.SUCCESS


class CheckBatteryAndDecide(py_trees.behaviour.Behaviour):
    """Unisce controllo soglia critica (<10%) e motore decisionale predittivo.

    Contratto verso il Root Selector di Paolo:
    - Restituisce Status.FAILURE se la batteria e' sufficiente (continua pattuglia).
    - Restituisce Status.SUCCESS se serve rientrare in WP1 e ricaricare.
    """

    def __init__(
        self,
        decision_engine: PatrolDecisionEngine,
        critical_pct: float = 10.0,
        name: str = 'CheckBatteryAndDecide',
    ):
        super().__init__(name)
        self.engine = decision_engine
        self.critical_ratio = float(critical_pct) / 100.0
        self.node = None
        self.decision_pub = None
        self.state_pub = None
        self.last_evaluated_index = None

        self.blackboard = self.attach_blackboard_client(name=self.name)
        self.blackboard.register_key(key='battery/percentage', access=Access.READ)
        self.blackboard.register_key(key='battery/needs_charging', access=Access.READ)
        self.blackboard.register_key(key='battery/needs_charging', access=Access.WRITE)
        self.blackboard.register_key(key='/patrol/waypoint_index', access=Access.READ)

    def setup(self, **kwargs):
        self.node = kwargs['node']
        self.decision_pub = self.node.create_publisher(String, '/patrol/decision', 10)
        self.state_pub = self.node.create_publisher(String, '/patrol/mission_state', 10)

    def update(self) -> Status:
        if not self.blackboard.exists('battery/percentage'):
            return Status.FAILURE

        pct_ratio = float(self.blackboard.get('battery/percentage'))
        pct_100 = pct_ratio * 100.0

        # Se un rientro/ricarica e' gia' in corso, mantieni attivo il ramo di priorita'
        if (
            self.blackboard.exists('battery/needs_charging')
            and bool(self.blackboard.get('battery/needs_charging'))
        ):
            return Status.SUCCESS

        # 1. Controllo emergenza (failsafe) anche a meta' tratto
        if pct_ratio < self.critical_ratio:
            warn_msg = (
                f'EMERGENZA: batteria {pct_100:.1f}% < '
                f'{self.critical_ratio * 100.0:.1f}% -> TORNO'
            )
            self.node.get_logger().warn(f'[CheckBatteryAndDecide] {warn_msg}')
            _publish_state(self.decision_pub, warn_msg)
            _publish_state(self.state_pub, 'RIENTRO')
            self.blackboard.set('battery/needs_charging', True)
            self.last_evaluated_index = None
            return Status.SUCCESS

        # 2. Controllo predittivo sul waypoint target corrente (/patrol/waypoint_index: 0..8)
        if not self.blackboard.exists('/patrol/waypoint_index'):
            return Status.FAILURE

        wp_index = int(self.blackboard.get('/patrol/waypoint_index'))

        # Valuta il tratto una sola volta per ogni cambio di waypoint target
        if wp_index != self.last_evaluated_index:
            self.last_evaluated_index = wp_index
            can_go, decision_text, _ = self.engine.evaluate_from_bb_index(
                wp_index, pct_100, after_recharge=False
            )
            self.node.get_logger().info(f'[CheckBatteryAndDecide] {decision_text}')
            _publish_state(self.decision_pub, decision_text)

            if not can_go:
                _publish_state(self.state_pub, 'RIENTRO')
                self.blackboard.set('battery/needs_charging', True)
                self.last_evaluated_index = None
                return Status.SUCCESS

            _publish_state(self.state_pub, 'PATTUGLIA')

        return Status.FAILURE


class ChargeUntilReady(py_trees.behaviour.Behaviour):
    """Attiva la ricarica in WP1 tramite /battery/set_charging e attende la carica target."""

    def __init__(self, target_pct: float = 100.0, name: str = 'ChargeUntilReady'):
        super().__init__(name)
        self.target_ratio = float(target_pct) / 100.0
        self.node = None
        self.cli = None
        self.state_pub = None
        self._start_sent = False
        self._stop_sent = False
        self._stop_future = None

        self.blackboard = self.attach_blackboard_client(name=self.name)
        self.blackboard.register_key(key='battery/percentage', access=Access.READ)
        self.blackboard.register_key(key='battery/power_supply_status', access=Access.READ)
        self.blackboard.register_key(key='battery/needs_charging', access=Access.WRITE)
        self.blackboard.register_key(key='/patrol/waypoint_index', access=Access.WRITE)

    def setup(self, **kwargs):
        self.node = kwargs['node']
        self.cli = self.node.create_client(SetBool, '/battery/set_charging')
        self.state_pub = self.node.create_publisher(String, '/patrol/mission_state', 10)

    def initialise(self):
        self._start_sent = False
        self._stop_sent = False
        self._stop_future = None

    def _call_set_charging(self, enable: bool):
        req = SetBool.Request()
        req.data = bool(enable)
        return self.cli.call_async(req)

    def update(self) -> Status:
        if not self.cli.service_is_ready():
            return Status.RUNNING

        # Fase 1: avvia ricarica appena arrivato in WP1
        if not self._start_sent:
            self._call_set_charging(True)
            self._start_sent = True
            _publish_state(self.state_pub, 'IN_RICARICA')
            self.node.get_logger().info('[ChargeUntilReady] Ricarica avviata in WP1.')
            return Status.RUNNING

        # Fase 3: attesa completamento chiamata di arresto ricarica
        if self._stop_sent:
            if self._stop_future is not None and not self._stop_future.done():
                return Status.RUNNING
            self.blackboard.set('battery/needs_charging', False)
            self.blackboard.set('/patrol/waypoint_index', 0)
            _publish_state(self.state_pub, 'PATTUGLIA')
            self.node.get_logger().info(
                '[ChargeUntilReady] Ricarica completata: ripartenza verso WP2.'
            )
            return Status.SUCCESS

        # Fase 2: monitora il livello batteria fino a target_ratio
        pct = float(self.blackboard.get('battery/percentage'))
        status = int(self.blackboard.get('battery/power_supply_status'))
        if pct >= self.target_ratio or status == BatteryState.POWER_SUPPLY_STATUS_FULL:
            self._stop_future = self._call_set_charging(False)
            self._stop_sent = True
            return Status.RUNNING

        return Status.RUNNING

    def terminate(self, new_status: Status):
        if self._start_sent and not self._stop_sent and self.cli.service_is_ready():
            self._call_set_charging(False)


def create_priority_branch(go_to_waypoint_factory) -> py_trees.composites.Sequence:
    """Costruisce il ramo di priorita' per patrol_robot_navigation/behaviors/priority.py."""
    pkg_share = get_package_share_directory('robot_battery')
    battery_yaml = os.path.join(pkg_share, 'config', 'battery_params.yaml')
    table_yaml = os.path.join(pkg_share, 'config', 'tabella_consumi.yaml')

    with open(battery_yaml, 'r', encoding='utf-8') as f:
        batt_cfg = yaml.safe_load(f).get('battery_node', {}).get('ros__parameters', {})

    soglia_critica = float(batt_cfg.get('soglia_critica', 10.0))
    batteria_ripartenza = float(batt_cfg.get('batteria_ripartenza', 100.0))

    table, _ = load_and_validate_consumption_table(table_yaml, battery_yaml)
    csv_output_path = os.path.expanduser('~/Desktop/ros2_ws/registro_decisioni.csv')
    engine = PatrolDecisionEngine(table, csv_path=csv_output_path)

    # Sequenza interna con memory=True: non riavvia GoToWaypoint('WP1') durante la ricarica
    charging_seq = py_trees.composites.Sequence(name='RientroERicarica', memory=True)
    charging_seq.add_children([
        CheckBatteryAndDecide(
            decision_engine=engine,
            critical_pct=soglia_critica,
            name='CheckBatteryAndDecide',
        ),
        go_to_waypoint_factory('WP1'),
        ChargeUntilReady(target_pct=batteria_ripartenza, name='ChargeUntilReady'),
    ])

    # Sequenza esterna con memory=False: aggiorna BatteryToBB sulla Blackboard a ogni tick
    priority_seq = py_trees.composites.Sequence(name='RamoBatteria', memory=False)
    priority_seq.add_children([
        BatteryToBB(name='BatteryToBB'),
        charging_seq,
    ])
    return priority_seq