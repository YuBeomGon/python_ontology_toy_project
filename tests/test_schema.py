"""
tests/test_schema.py
SchemaRegistry 단위 테스트 (WBS-4).
"""

from ontology_core.model import ClassDef, RelationDef
from ontology_core.schema import SchemaRegistry


def test_add_and_get_class() -> None:
    reg = SchemaRegistry()
    reg.add_class(ClassDef(id="Sensor"))
    reg.add_class(ClassDef(id="TemperatureSensor", parent_ids=frozenset({"Sensor"})))
    assert reg.get_class("Sensor") == ClassDef(id="Sensor")
    temp = reg.get_class("TemperatureSensor")
    assert temp is not None
    assert temp.parent_ids == frozenset({"Sensor"})
    assert reg.get_class("Missing") is None
    assert len(reg.classes) == 2


def test_add_and_get_relation() -> None:
    reg = SchemaRegistry()
    reg.add_relation(RelationDef(id="installedOn", domain="Sensor", range="Equipment"))
    rel = reg.get_relation("installedOn")
    assert rel is not None
    assert rel.domain == "Sensor"
    assert rel.range == "Equipment"
    assert reg.get_relation("missing") is None
    assert len(reg.relations) == 1
