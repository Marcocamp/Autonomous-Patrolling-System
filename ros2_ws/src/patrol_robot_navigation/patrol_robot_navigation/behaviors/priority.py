"""Punto di estensione: ramo ad alta priorità (batteria/ricarica, persona 3)."""
from patrol_robot_navigation.behaviors.go_to_waypoint import GoToWaypoint
from robot_battery.bt_charging import create_priority_branch as _build_battery_branch

def create_priority_branch():
    return _build_battery_branch(go_to_waypoint_factory=GoToWaypoint)
