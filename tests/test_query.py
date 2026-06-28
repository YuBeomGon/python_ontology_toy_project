"""
tests/test_query.py
query helper 단위 테스트 (WBS-8).
"""

from ontology_core.graph import OntologyGraph
from ontology_core.query import (
    get_all_children,
    get_all_parents,
    get_equipment_sensors,
    get_sensor_context,
    get_types,
)


def test_get_types() -> None:
    graph = OntologyGraph()
    graph.add_fact("T1", "type", "TemperatureSensor")
    graph.add_fact("T1", "type", "Sensor")
    graph.add_fact("T1", "installedOn", "R1")
    assert get_types(graph, "T1") == {"TemperatureSensor", "Sensor"}
    assert get_types(graph, "Unknown") == set()


def test_get_all_parents() -> None:
    graph = OntologyGraph()
    graph.add_fact("Pump", "partOf", "Unit")
    graph.add_fact("Unit", "partOf", "Line")
    graph.add_fact("Line", "partOf", "Factory")
    assert get_all_parents(graph, "Pump") == {"Unit", "Line", "Factory"}
    assert get_all_parents(graph, "Factory") == set()


def test_get_all_children() -> None:
    graph = OntologyGraph()
    graph.add_fact("Pump", "partOf", "Unit")
    graph.add_fact("Unit", "partOf", "Line")
    graph.add_fact("Line", "partOf", "Factory")
    assert get_all_children(graph, "Factory") == {"Line", "Unit", "Pump"}
    assert get_all_children(graph, "Pump") == set()


def test_get_sensor_context() -> None:
    graph = OntologyGraph()
    graph.add_fact("T1", "type", "TemperatureSensor")
    graph.add_fact("T1", "installedOn", "R1")
    graph.add_fact("T1", "observes", "R1_Temperature")
    graph.add_fact("T1", "hasUnit", "Celsius")
    graph.add_fact("R1", "partOf", "Line1")
    graph.add_fact("Line1", "partOf", "Factory")
    ctx = get_sensor_context(graph, "T1")
    assert ctx["types"] == {"TemperatureSensor"}
    assert ctx["equipment"] == {"R1"}
    assert ctx["variable"] == {"R1_Temperature"}
    assert ctx["unit"] == {"Celsius"}
    assert ctx["parents"] == {"Line1", "Factory"}


def test_get_equipment_sensors() -> None:
    graph = OntologyGraph()
    graph.add_fact("T1", "installedOn", "R1")
    graph.add_fact("P1", "installedOn", "R1")
    graph.add_fact("F1", "installedOn", "OtherEquipment")
    assert get_equipment_sensors(graph, "R1") == {"T1", "P1"}
    assert get_equipment_sensors(graph, "Unknown") == set()
