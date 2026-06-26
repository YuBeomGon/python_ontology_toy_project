"""
tests/test_graph.py
OntologyGraph 단위 테스트 (WBS-3.1: add_fact, add_facts, query).
"""

from ontology_core.graph import OntologyGraph
from ontology_core.model import Fact


def test_add_fact_and_query_all() -> None:
    g = OntologyGraph()
    g.add_fact("T101", "installedOn", "Reactor_01")
    facts = g.query()
    assert len(facts) == 1
    assert facts[0] == Fact("T101", "installedOn", "Reactor_01")


def test_add_facts_bulk() -> None:
    g = OntologyGraph()
    g.add_facts([Fact("a", "p", "b"), Fact("c", "p", "d")])
    assert len(g.query()) == 2


def test_query_pattern_filters() -> None:
    g = OntologyGraph()
    g.add_fact("T101", "installedOn", "Reactor_01")
    g.add_fact("T101", "observes", "Reactor_01_Temperature")
    g.add_fact("T102", "installedOn", "Reactor_02")
    assert len(g.query(subject="T101")) == 2
    assert len(g.query(predicate="installedOn")) == 2
    matches = g.query(subject="T101", predicate="observes")
    assert len(matches) == 1
    assert matches[0].object == "Reactor_01_Temperature"


def test_duplicate_facts_deduplicated() -> None:
    g = OntologyGraph()
    g.add_fact("T101", "installedOn", "Reactor_01")
    g.add_fact("T101", "installedOn", "Reactor_01")
    assert len(g.query()) == 1


def test_objects_index() -> None:
    g = OntologyGraph()
    g.add_fact("T101", "observes", "V1")
    g.add_fact("T101", "observes", "V2")
    g.add_fact("T101", "installedOn", "R1")
    assert g.objects("T101", "observes") == {"V1", "V2"}
    assert g.objects("T101", "installedOn") == {"R1"}
    assert g.objects("T101", "missing") == set()


def test_subjects_index() -> None:
    g = OntologyGraph()
    g.add_fact("T101", "installedOn", "Reactor_01")
    g.add_fact("T102", "installedOn", "Reactor_01")
    assert g.subjects("installedOn", "Reactor_01") == {"T101", "T102"}
    assert g.subjects("installedOn", "missing") == set()


def test_has_fact() -> None:
    g = OntologyGraph()
    g.add_fact("T101", "installedOn", "Reactor_01")
    assert g.has_fact("T101", "installedOn", "Reactor_01") is True
    assert g.has_fact("T101", "installedOn", "Reactor_99") is False


def test_objects_returns_defensive_copy() -> None:
    g = OntologyGraph()
    g.add_fact("T101", "observes", "V1")
    objs = g.objects("T101", "observes")
    objs.add("MUTATED")
    assert g.objects("T101", "observes") == {"V1"}


def test_remove_fact_updates_set_and_index() -> None:
    g = OntologyGraph()
    g.add_fact("T101", "installedOn", "Reactor_01")
    g.add_fact("T101", "observes", "V1")
    g.remove_fact("T101", "installedOn", "Reactor_01")
    assert g.query(subject="T101", predicate="installedOn") == []
    assert g.objects("T101", "installedOn") == set()
    assert g.subjects("installedOn", "Reactor_01") == set()
    assert g.has_fact("T101", "installedOn", "Reactor_01") is False
    assert g.has_fact("T101", "observes", "V1") is True


def test_remove_nonexistent_fact_is_noop() -> None:
    g = OntologyGraph()
    g.add_fact("T101", "observes", "V1")
    g.remove_fact("T101", "installedOn", "Nope")
    assert len(g.query()) == 1
    assert g.has_fact("T101", "observes", "V1") is True
