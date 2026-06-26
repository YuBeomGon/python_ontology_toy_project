"""
tests/test_query.py
query helper 단위 테스트 (WBS-8).
"""

from ontology_core.graph import OntologyGraph
from ontology_core.query import get_types


def test_get_types() -> None:
    graph = OntologyGraph()
    graph.add_fact("T1", "type", "TemperatureSensor")
    graph.add_fact("T1", "type", "Sensor")
    graph.add_fact("T1", "installedOn", "R1")
    assert get_types(graph, "T1") == {"TemperatureSensor", "Sensor"}
    assert get_types(graph, "Unknown") == set()
