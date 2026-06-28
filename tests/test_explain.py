"""
tests/test_explain.py
explain_path 단위 테스트 (WBS-8.6).
"""

from ontology_core.explain import explain_path
from ontology_core.graph import OntologyGraph


def _factory_graph() -> OntologyGraph:
    graph = OntologyGraph()
    # sensor는 installedOn으로 설비에 붙고, 설비는 partOf 체인으로 factory까지 올라간다.
    graph.add_fact("T1", "installedOn", "R1")
    graph.add_fact("T1", "observes", "R1_Temperature")  # iri distractor (dead-end)
    graph.add_fact("T1", "hasUnit", "Celsius", object_type="literal")  # literal은 무시
    graph.add_fact("R1", "partOf", "Unit1")
    graph.add_fact("Unit1", "partOf", "Line1")
    graph.add_fact("Line1", "partOf", "Factory1")
    return graph


def test_explain_path_from_sensor() -> None:
    path = explain_path(_factory_graph(), "T1", "Factory1")
    assert path == [
        "T1 installedOn R1",
        "R1 partOf Unit1",
        "Unit1 partOf Line1",
        "Line1 partOf Factory1",
    ]


def test_explain_path_from_equipment() -> None:
    path = explain_path(_factory_graph(), "R1", "Factory1")
    assert path == [
        "R1 partOf Unit1",
        "Unit1 partOf Line1",
        "Line1 partOf Factory1",
    ]


def test_explain_path_no_route_returns_empty() -> None:
    assert explain_path(_factory_graph(), "R1", "Unknown") == []
