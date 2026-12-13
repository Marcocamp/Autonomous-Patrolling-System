"""Ripresa del giro dopo un'interruzione, con Nav2 e ramo di priorità finti."""
from pathlib import Path
import threading
import time

from nav2_msgs.action import NavigateToPose
from patrol_robot_navigation import test_waypoints
from patrol_robot_navigation.behaviors import patrol_tree
import py_trees
import py_trees_ros
import pytest
import rclpy
from rclpy.action import ActionServer, CancelResponse
from rclpy.callback_groups import ReentrantCallbackGroup
from rclpy.executors import MultiThreadedExecutor

# Dominio ROS separato: le mete di prova non devono arrivare a un Nav2 vero.
DOMINIO = 87
PACCHETTO = Path(__file__).resolve().parents[1]


class FakeNav2:
    """Action navigate_to_pose finta: accetta le mete e ne registra l'esito."""

    def __init__(self):
        self.log = []          # (nome waypoint, 'ok' | 'canceled')
        self.hold = None       # waypoint la cui prossima meta resta in corso
        self.holding = threading.Event()
        self.names = {}
        self.node = rclpy.create_node('fake_nav2')
        ActionServer(
            self.node, NavigateToPose, 'navigate_to_pose', self.execute,
            cancel_callback=lambda _: CancelResponse.ACCEPT,
            callback_group=ReentrantCallbackGroup())

    def execute(self, handle):
        position = handle.request.pose.pose.position
        name = self.names[(round(position.x, 2), round(position.y, 2))]
        held = name == self.hold
        if held:
            self.hold = None
            self.holding.set()
        end = time.monotonic() + (10.0 if held else 0.05)
        while time.monotonic() < end:
            if handle.is_cancel_requested:
                handle.canceled()
                self.log.append((name, 'canceled'))
                return NavigateToPose.Result()
            time.sleep(0.01)
        handle.succeed()
        self.log.append((name, 'ok'))
        return NavigateToPose.Result()


class FakePriority(py_trees.behaviour.Behaviour):
    """Prende il controllo (RUNNING) per i prossimi `ticks` tick."""

    def __init__(self):
        super().__init__(name='Priorita finta')
        self.ticks = 0

    def update(self):
        if self.ticks == 0:
            return py_trees.common.Status.FAILURE
        self.ticks -= 1
        return py_trees.common.Status.RUNNING


@pytest.fixture
def setup(monkeypatch):
    """Avvia il Nav2 finto e l'albero vero, con il ramo di priorità sostituito."""
    monkeypatch.setattr(
        test_waypoints, 'get_package_share_directory', lambda _: str(PACCHETTO))
    priority = FakePriority()
    monkeypatch.setattr(patrol_tree, 'create_priority_branch', lambda: priority)
    py_trees.blackboard.Blackboard.clear()

    rclpy.init(domain_id=DOMINIO)
    nav2 = FakeNav2()
    for name, pose in test_waypoints.load_route()[1]:
        key = (round(pose.pose.position.x, 2), round(pose.pose.position.y, 2))
        nav2.names[key] = name
    executor = MultiThreadedExecutor()
    executor.add_node(nav2.node)
    thread = threading.Thread(target=executor.spin, daemon=True)
    thread.start()
    tree = py_trees_ros.trees.BehaviourTree(patrol_tree.create_tree())
    tree.setup(node_name='patrol_bt_test', timeout=10.0)

    yield tree, nav2, priority

    tree.root.stop(py_trees.common.Status.INVALID)
    tree.shutdown()
    executor.shutdown()
    thread.join(timeout=2.0)
    nav2.node.destroy_node()
    rclpy.shutdown()


def tick_until(tree, condition, timeout=20.0):
    """Esegue tick e callback finché la condizione è vera."""
    end = time.monotonic() + timeout
    while not condition():
        assert time.monotonic() < end, 'tempo scaduto'
        tree.tick()
        for _ in range(5):
            rclpy.spin_once(tree.node, timeout_sec=0.02)


@pytest.mark.parametrize('interrotto', ['WP2', 'WP5', 'WP1'])
@pytest.mark.parametrize('durata', [1, 5])
@pytest.mark.parametrize('accettata', [True, False])
def test_riprende_dal_waypoint_interrotto(setup, interrotto, durata, accettata):
    """Dopo l'interruzione si torna allo stesso waypoint, poi il giro continua."""
    tree, nav2, priority = setup
    nav2.hold = interrotto
    goto = next(b for b in tree.root.iterate() if b.name == f'GoTo {interrotto}')
    if accettata:
        tick_until(tree, lambda: nav2.holding.is_set() and goto.goal_handle is not None)
    else:
        # Si ferma al tick che invia la meta, prima di leggere la risposta di Nav2.
        end = time.monotonic() + 20.0
        while goto.status != py_trees.common.Status.RUNNING:
            assert time.monotonic() < end, 'tempo scaduto'
            tree.tick()
            if goto.status != py_trees.common.Status.RUNNING:
                rclpy.spin_once(tree.node, timeout_sec=0.02)
        assert goto.goal_handle is None
    priority.ticks = durata
    giro = [f'WP{n}' for n in range(2, 10)] + ['WP1']
    i = giro.index(interrotto)
    # Fino all'interruzione, ripresa, fine giro e primi due del giro successivo.
    atteso = (
        [(n, 'ok') for n in giro[:i]]
        + [(interrotto, 'canceled')]
        + [(n, 'ok') for n in giro[i:]]
        + [('WP2', 'ok'), ('WP3', 'ok')])
    tick_until(tree, lambda: len(nav2.log) >= len(atteso))

    assert nav2.log[:len(atteso)] == atteso
