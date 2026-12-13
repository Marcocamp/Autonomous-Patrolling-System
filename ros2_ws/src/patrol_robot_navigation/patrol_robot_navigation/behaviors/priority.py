"""Punto di estensione: ramo ad alta priorità (batteria/ricarica, persona 3)."""
import py_trees


def create_priority_branch():
    """
    Restituisce il ramo prioritario, valutato a ogni tick prima del pattugliamento.

    Sostituire il placeholder con il proprio sotto-albero, rispettando il contratto:
    FAILURE = niente da fare, il pattugliamento continua;
    RUNNING o SUCCESS = il ramo prende il controllo e la meta in corso è annullata.

    Quando il ramo torna FAILURE il giro riprende dal waypoint che era in corso
    (blackboard /patrol/waypoint_index, da non modificare), con i tentativi
    azzerati. Il robot ci va direttamente da dove si trova.

    Il nodo ROS arriva in setup(**kwargs) come kwargs['node']; update() non deve
    bloccare, altrimenti si ferma tutto l'albero.
    """
    return py_trees.behaviours.Failure(name='Priorita (vuoto)')
