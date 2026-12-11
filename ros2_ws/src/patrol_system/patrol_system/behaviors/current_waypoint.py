"""Foglia SetCurrentWaypoint: segna il waypoint corrente su blackboard e topic."""
import py_trees
import py_trees_ros
from std_msgs.msg import String


class SetCurrentWaypoint(py_trees.behaviour.Behaviour):
    """Scrive /patrol/waypoint_index e pubblica il nome su /patrol/current_waypoint."""

    def __init__(self, nome, indice):
        super().__init__(name=f'Corrente {nome}')
        self.nome = nome
        self.indice = indice
        self.blackboard = self.attach_blackboard_client(name=self.name)
        self.blackboard.register_key(
            key='/patrol/waypoint_index', access=py_trees.common.Access.WRITE)
        self.publisher = None

    def setup(self, **kwargs):
        # QoS latched: chi si iscrive dopo riceve comunque l'ultimo valore.
        self.publisher = kwargs['node'].create_publisher(
            String, '/patrol/current_waypoint',
            py_trees_ros.utilities.qos_profile_latched())

    def update(self):
        self.blackboard.set('/patrol/waypoint_index', self.indice)
        self.publisher.publish(String(data=self.nome))
        return py_trees.common.Status.SUCCESS
