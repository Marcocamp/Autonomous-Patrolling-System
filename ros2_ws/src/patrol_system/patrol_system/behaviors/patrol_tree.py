"""Behavior tree di pattugliamento: WP2..WP9 e ritorno a WP1, in loop."""
import operator

from nav2_simple_commander.robot_navigator import BasicNavigator
from patrol_system.behaviors.current_waypoint import SetCurrentWaypoint
from patrol_system.behaviors.go_to_waypoint import GoToWaypoint
from patrol_system.behaviors.priority import create_priority_branch
from patrol_system.test_waypoints import load_route
import py_trees
import py_trees_ros
import rclpy
from rclpy.signals import SignalHandlerOptions

TENTATIVI = 2
PERIODO_TICK_MS = 500
INDICE = '/patrol/waypoint_index'


def create_visit(nome, indice):
    """Visita di un waypoint: dopo TENTATIVI fallimenti si passa al successivo."""
    retry = py_trees.decorators.Retry(
        name=f'Retry {nome}', child=GoToWaypoint(nome), num_failures=TENTATIVI)
    skip = py_trees.decorators.FailureIsSuccess(name=f'Salta {nome}', child=retry)
    vai = py_trees.composites.Sequence(name=f'Vai {nome}', memory=True)
    vai.add_children([SetCurrentWaypoint(nome, indice), skip])

    # Dopo un'interruzione il giro riparte dal primo figlio: i waypoint che
    # precedono quello salvato sulla blackboard risultano fatti e vengono saltati.
    fatto = py_trees.behaviours.CheckBlackboardVariableValue(
        name=f'Fatto {nome}',
        check=py_trees.common.ComparisonExpression(INDICE, indice, operator.gt))
    visita = py_trees.composites.Selector(name=f'Visita {nome}', memory=True)
    visita.add_children([fatto, vai])
    return visita


def create_tree():
    """Costruisce l'albero: Selector[priorità, Repeat(Sequence dei waypoint)]."""
    _, goals = load_route()
    giro = py_trees.composites.Sequence(name='Giro', memory=True)
    giro.add_children(
        [create_visit(nome, i) for i, (nome, _) in enumerate(goals)])
    # A giro finito l'indice torna a 0, altrimenti il giro dopo salterebbe tutto.
    giro.add_child(py_trees.behaviours.SetBlackboardVariable(
        name='Nuovo giro', variable_name=INDICE, variable_value=0, overwrite=True))
    py_trees.blackboard.Blackboard.set(INDICE, 0)
    pattuglia = py_trees.decorators.Repeat(name='Loop', child=giro, num_success=-1)

    # memory=False: il ramo prioritario è rivalutato a ogni tick.
    root = py_trees.composites.Selector(name='Root', memory=False)
    root.add_children([create_priority_branch(), pattuglia])
    return root


def main():
    """Attende Nav2, poi esegue l'albero e ne stampa lo stato quando cambia."""
    # Senza i gestori di rclpy, Ctrl+C lascia il contesto attivo per annullare la meta.
    rclpy.init(signal_handler_options=SignalHandlerOptions.NO)
    tree = None
    last = []

    def print_tree(tree):
        state = [(b.name, b.status) for b in tree.root.iterate()]
        if state != last:
            last[:] = state
            print(py_trees.display.unicode_tree(tree.root, show_status=True), flush=True)

    try:
        # Attende solo bt_navigator: la posa iniziale la imposta già AMCL da
        # nav2_params.yaml (il default di waitUntilNav2Active la sovrascriverebbe).
        navigator = BasicNavigator()
        navigator.waitUntilNav2Active(localizer='robot_localization')
        navigator.destroy_node()

        tree = py_trees_ros.trees.BehaviourTree(create_tree())
        tree.setup(node_name='patrol_bt', timeout=30.0)
        tree.tick_tock(period_ms=PERIODO_TICK_MS, post_tick_handler=print_tree)
        rclpy.spin(tree.node)
    except KeyboardInterrupt:
        pass
    finally:
        if tree is not None and tree.node is not None:
            # Interrompe i nodi RUNNING (annulla la meta) e lascia partire la richiesta.
            tree.timer.cancel()
            tree.root.stop(py_trees.common.Status.INVALID)
            rclpy.spin_once(tree.node, timeout_sec=0.5)
            tree.shutdown()
        rclpy.try_shutdown()
