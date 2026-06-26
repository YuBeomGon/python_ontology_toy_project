"""
tests/test_model.py
ontology_core.model DTO 단위 테스트 (WBS-2.1).
"""

import dataclasses

import pytest

from ontology_core.model import ClassDef, Fact, RelationDef, ValidationIssue


def test_classdef_fields_and_defaults() -> None:
    c = ClassDef(id="TemperatureSensor", parent_ids=frozenset({"Sensor"}))
    assert c.id == "TemperatureSensor"
    assert c.label is None
    assert c.parent_ids == frozenset({"Sensor"})
    assert c.description is None


def test_relationdef_fields_and_defaults() -> None:
    r = RelationDef(id="installedOn", domain="Sensor", range="Equipment", inverse_of="hasSensor")
    assert r.id == "installedOn"
    assert r.domain == "Sensor"
    assert r.range == "Equipment"
    assert r.inverse_of == "hasSensor"
    assert r.transitive is False
    assert r.symmetric is False
    assert r.functional is False


def test_fact_fields_and_defaults() -> None:
    f = Fact(subject="T101", predicate="installedOn", object="Reactor_01")
    assert f.subject == "T101"
    assert f.predicate == "installedOn"
    assert f.object == "Reactor_01"
    assert f.object_type == "iri"
    assert f.source is None


def test_validation_issue_fields_and_defaults() -> None:
    issue = ValidationIssue(severity="error", code="DOMAIN_MISMATCH", message="bad")
    assert issue.severity == "error"
    assert issue.code == "DOMAIN_MISMATCH"
    assert issue.message == "bad"
    assert issue.subject is None
    assert issue.predicate is None
    assert issue.object is None


def test_dtos_are_frozen() -> None:
    c = ClassDef(id="Sensor")
    with pytest.raises(dataclasses.FrozenInstanceError):
        c.id = "X"


def test_dtos_equality_by_value() -> None:
    assert ClassDef(id="Sensor") == ClassDef(id="Sensor")
    assert Fact("a", "b", "c") == Fact("a", "b", "c")
    assert RelationDef(id="partOf", transitive=True) != RelationDef(id="partOf")
