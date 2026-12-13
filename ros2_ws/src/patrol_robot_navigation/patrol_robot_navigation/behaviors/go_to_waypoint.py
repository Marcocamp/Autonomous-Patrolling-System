"""Foglia GoToWaypoint: raggiunge un waypoint con l'action NavigateToPose di Nav2."""
from nav2_msgs.action import NavigateToPose
from patrol_robot_navigation.test_waypoints import load_route
import py_trees
import py_trees_ros


class GoToWaypoint(py_trees_ros.action_clients.FromConstant):
    """
    RUNNING mentre naviga, SUCCESS all'arrivo, FAILURE se la meta fallisce.

    La classe base invia la meta senza bloccare il tick e la annulla se il ramo
    viene interrotto da uno a priorità più alta.
    """

    def __init__(self, nome):
        _, goals = load_route()
        super().__init__(
            name=f'GoTo {nome}',
            action_type=NavigateToPose,
            action_name='navigate_to_pose',
            action_goal=NavigateToPose.Goal(pose=dict(goals)[nome]),
        )

    # Dopo un'interruzione questo stesso nodo invia una meta nuova: le risposte
    # in ritardo di quella vecchia non devono essere attribuite alla nuova.
    def goal_response_callback(self, future):
        interrotta = self.status == py_trees.common.Status.INVALID
        if interrotta or future is not self.send_goal_future:
            # Meta accettata dopo l'interruzione: va annullata, non seguita.
            handle = future.result()
            if handle is not None and handle.accepted:
                handle.cancel_goal_async()
            return
        super().goal_response_callback(future)

    def get_result_callback(self, future):
        if future is self.get_result_future:
            super().get_result_callback(future)
