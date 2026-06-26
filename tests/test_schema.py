"""
tests/test_schema.py
SchemaRegistry 단위 테스트 (WBS-4).
"""

from ontology_core.model import (
    AllowedObjectClassConstraint,
    ClassDef,
    EnumValueConstraint,
    RelationDef,
    RequiredRelationConstraint,
)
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


def test_get_all_superclasses() -> None:
    reg = SchemaRegistry()
    reg.add_class(ClassDef(id="Thing"))
    reg.add_class(ClassDef(id="Asset", parent_ids=frozenset({"Thing"})))
    reg.add_class(ClassDef(id="Sensor", parent_ids=frozenset({"Asset"})))
    reg.add_class(ClassDef(id="TemperatureSensor", parent_ids=frozenset({"Sensor"})))
    assert reg.get_all_superclasses("TemperatureSensor") == {"Sensor", "Asset", "Thing"}
    assert reg.get_all_superclasses("Thing") == set()
    assert reg.get_all_superclasses("Unknown") == set()


def test_is_subclass_of() -> None:
    reg = SchemaRegistry()
    reg.add_class(ClassDef(id="Thing"))
    reg.add_class(ClassDef(id="Asset", parent_ids=frozenset({"Thing"})))
    reg.add_class(ClassDef(id="Sensor", parent_ids=frozenset({"Asset"})))
    reg.add_class(ClassDef(id="TemperatureSensor", parent_ids=frozenset({"Sensor"})))
    assert reg.is_subclass_of("TemperatureSensor", "Sensor") is True
    assert reg.is_subclass_of("TemperatureSensor", "Thing") is True
    assert reg.is_subclass_of("TemperatureSensor", "TemperatureSensor") is True
    assert reg.is_subclass_of("Sensor", "TemperatureSensor") is False
    assert reg.is_subclass_of("Thing", "Asset") is False


def test_get_all_superclasses_is_cycle_safe() -> None:
    # parent_ids에 cycle(A->B->A)이 있어도 무한 루프 없이 종료해야 한다.
    reg = SchemaRegistry()
    reg.add_class(ClassDef(id="A", parent_ids=frozenset({"B"})))
    reg.add_class(ClassDef(id="B", parent_ids=frozenset({"A"})))
    assert reg.get_all_superclasses("A") == {"A", "B"}
    assert reg.is_subclass_of("A", "B") is True


def test_constraint_registry() -> None:
    reg = SchemaRegistry()
    reg.add_required_relation(RequiredRelationConstraint("Sensor", "installedOn"))
    enum = EnumValueConstraint("Sensor", "hasUnit", frozenset({"Celsius", "bar"}))
    reg.add_enum_value(enum)
    compat = AllowedObjectClassConstraint("TemperatureSensor", "observes", "TemperatureVariable")
    reg.add_compatibility_rule(compat)
    assert len(reg.required_relations) == 1
    assert reg.required_relations[0].target_class == "Sensor"
    assert "Celsius" in reg.enum_values[0].allowed_values
    assert reg.compatibility_rules[0].object_class == "TemperatureVariable"
