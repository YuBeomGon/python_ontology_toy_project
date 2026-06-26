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


def test_load_facts_object_column_maps_to_object_field(tmp_path: Path) -> None:
    # CSV 헤더 'object'가 코드 내부 Fact.object(object_ 인자)로 안전하게 매핑되는지 검증한다.
    csv_path = tmp_path / "mini.csv"
    csv_path.write_text(
        "subject,predicate,object,object_type,source\n"
        "T1,installedOn,Reactor_9,iri,unit\n"
        "T1,hasUnit,Celsius,literal,unit\n",
        encoding="utf-8",
    )
    graph = load_facts(csv_path)
    assert len(graph.query()) == 2
    celsius = graph.query(object_="Celsius")
    assert len(celsius) == 1
    assert celsius[0].object == "Celsius"
    assert celsius[0].object_type == "literal"
    assert graph.has_fact("T1", "installedOn", "Reactor_9")


def test_load_facts_minimal_header_uses_defaults(tmp_path: Path) -> None:
    # object_type/source 컬럼이 없어도 기본값(iri/None)으로 안전하게 로딩한다.
    csv_path = tmp_path / "minimal.csv"
    csv_path.write_text(
        "subject,predicate,object\nT2,observes,V_9\n",
        encoding="utf-8",
    )
    graph = load_facts(csv_path)
    facts = graph.query()
    assert len(facts) == 1
    assert facts[0].object_type == "iri"
    assert facts[0].source is None


def test_load_bad_triples_count() -> None:
    # 제약을 위반하는 bad sample도 loader 단계에서는 그대로 적재된다(검증은 validator 몫).
    graph = load_facts(DATA_DIR / "bad_triples.csv")
    assert len(graph.query()) == 20
    assert graph.has_fact("S_BAD_TEMP", "type", "TemperatureSensor")
