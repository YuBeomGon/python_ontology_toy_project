"""
tests/test_loader.py
loader 단위 테스트 (WBS-5: YAML schema loader / CSV fact loader).
"""

from pathlib import Path

from ontology_core.loader import load_facts, load_schema

DATA_DIR = Path(__file__).resolve().parents[1] / "data"


def test_load_schema_counts() -> None:
    schema = load_schema(DATA_DIR / "factory_schema.yaml")
    assert len(schema.classes) == 29
    assert len(schema.relations) == 22


def test_load_schema_class_hierarchy() -> None:
    schema = load_schema(DATA_DIR / "factory_schema.yaml")
    temp = schema.get_class("TemperatureSensor")
    assert temp is not None
    assert temp.parent_ids == frozenset({"Sensor"})
    # 최상위 class는 parent가 없다.
    thing = schema.get_class("Thing")
    assert thing is not None
    assert thing.parent_ids == frozenset()
    assert thing.description == "Top concept."


def test_load_schema_relation_properties() -> None:
    schema = load_schema(DATA_DIR / "factory_schema.yaml")
    part_of = schema.get_relation("partOf")
    assert part_of is not None
    assert part_of.domain == "Asset"
    assert part_of.range == "Asset"
    assert part_of.transitive is True
    assert part_of.inverse_of == "hasPart"
    connected = schema.get_relation("connectedTo")
    assert connected is not None
    assert connected.symmetric is True


def test_load_schema_constraints() -> None:
    schema = load_schema(DATA_DIR / "factory_schema.yaml")
    assert len(schema.required_relations) == 4
    assert len(schema.enum_values) == 2
    assert len(schema.compatibility_rules) == 4
    units = next(
        c for c in schema.enum_values if c.target_class == "Sensor" and c.predicate == "hasUnit"
    )
    assert "Celsius" in units.allowed_values
    compat = next(
        c for c in schema.compatibility_rules if c.subject_class == "TemperatureSensor"
    )
    assert compat.object_class == "TemperatureVariable"


def test_load_facts_count() -> None:
    graph = load_facts(DATA_DIR / "factory_triples.csv")
    assert len(graph.query()) == 1242


def test_load_facts_preserves_fields() -> None:
    graph = load_facts(DATA_DIR / "factory_triples.csv")
    facts = graph.query(subject="Thing", predicate="type")
    assert len(facts) == 1
    fact = facts[0]
    assert fact.object == "Class"
    assert fact.object_type == "iri"
    assert fact.source == "schema"
    assert graph.has_fact("Asset", "subClassOf", "Thing")
