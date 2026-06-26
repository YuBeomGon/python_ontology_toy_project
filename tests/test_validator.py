"""
tests/test_validator.py
validator 단위 테스트 (WBS-6).
"""

from pathlib import Path

from ontology_core.graph import OntologyGraph
from ontology_core.loader import load_facts, load_schema
from ontology_core.model import (
    AllowedObjectClassConstraint,
    ClassDef,
    EnumValueConstraint,
    RelationDef,
    RequiredRelationConstraint,
)
from ontology_core.schema import SchemaRegistry
from ontology_core.validator import validate

DATA_DIR = Path(__file__).resolve().parents[1] / "data"


def test_validate_returns_list() -> None:
    # entrypoint 계약: (graph, schema)를 받아 list[ValidationIssue]를 반환한다.
    issues = validate(OntologyGraph(), SchemaRegistry())
    assert isinstance(issues, list)
    assert issues == []


def test_unknown_relation_detected() -> None:
    schema = SchemaRegistry()
    schema.add_relation(RelationDef(id="installedOn", domain="Sensor", range="Equipment"))
    graph = OntologyGraph()
    graph.add_fact("T1", "installedOn", "R1")  # 등록된 relation
    graph.add_fact("T1", "type", "Sensor")  # built-in predicate
    graph.add_fact("T1", "installedAt", "R1")  # 미등록 relation
    unknown = [i for i in validate(graph, schema) if i.code == "UNKNOWN_RELATION"]
    assert len(unknown) == 1
    assert unknown[0].predicate == "installedAt"
    assert unknown[0].severity == "error"


def test_unknown_class_detected() -> None:
    schema = SchemaRegistry()
    schema.add_class(ClassDef(id="Sensor"))
    graph = OntologyGraph()
    graph.add_fact("T1", "type", "Sensor")  # instance가 등록된 class를 type으로 가짐
    graph.add_fact("Sensor", "type", "Class")  # class 선언(주어가 class) → 검사 제외
    graph.add_fact("T2", "type", "GhostClass")  # 미등록 class
    unknown = [i for i in validate(graph, schema) if i.code == "UNKNOWN_CLASS"]
    assert len(unknown) == 1
    assert unknown[0].object == "GhostClass"
    assert unknown[0].severity == "error"


def test_unknown_instance_detected() -> None:
    schema = SchemaRegistry()
    schema.add_class(ClassDef(id="Sensor"))
    schema.add_class(ClassDef(id="Equipment"))
    schema.add_relation(RelationDef(id="installedOn", domain="Sensor", range="Equipment"))
    graph = OntologyGraph()
    graph.add_fact("T1", "type", "Sensor")
    graph.add_fact("R1", "type", "Equipment")
    graph.add_fact("T1", "installedOn", "R1")  # R1은 주어로 정의됨 → OK
    graph.add_fact("T1", "installedOn", "GHOST")  # GHOST는 어디에도 정의되지 않음 → 위반
    inst = [i for i in validate(graph, schema) if i.code == "UNKNOWN_INSTANCE"]
    assert len(inst) == 1
    assert inst[0].object == "GHOST"
    assert inst[0].severity == "error"


def _sensor_schema() -> SchemaRegistry:
    schema = SchemaRegistry()
    schema.add_class(ClassDef(id="Equipment"))
    schema.add_class(ClassDef(id="Sensor"))
    schema.add_class(ClassDef(id="TemperatureSensor", parent_ids=frozenset({"Sensor"})))
    schema.add_relation(RelationDef(id="installedOn", domain="Sensor", range="Equipment"))
    return schema


def test_domain_mismatch_detected() -> None:
    schema = _sensor_schema()
    graph = OntologyGraph()
    # 호환: TemperatureSensor는 Sensor의 subclass → OK
    graph.add_fact("T1", "type", "TemperatureSensor")
    graph.add_fact("T1", "installedOn", "R1")
    # 위반: Equipment는 Sensor가 아니므로 installedOn domain과 불일치
    graph.add_fact("E1", "type", "Equipment")
    graph.add_fact("E1", "installedOn", "R2")
    dom = [i for i in validate(graph, schema) if i.code == "DOMAIN_MISMATCH"]
    assert len(dom) == 1
    assert dom[0].subject == "E1"
    assert dom[0].severity == "error"


def test_range_mismatch_is_warning() -> None:
    schema = _sensor_schema()  # installedOn: domain Sensor, range Equipment
    graph = OntologyGraph()
    graph.add_fact("T1", "type", "TemperatureSensor")  # 적격 subject
    graph.add_fact("T1", "installedOn", "X1")
    graph.add_fact("X1", "type", "Sensor")  # object가 Equipment가 아님 → range 불일치
    rng = [i for i in validate(graph, schema) if i.code == "RANGE_MISMATCH"]
    assert len(rng) == 1
    assert rng[0].object == "X1"
    # range 위반은 정상 데이터에서도 관용되는 soft 위반이므로 warning으로 둔다(SSOT: 정상 error 0).
    assert rng[0].severity == "warning"


def test_required_relation_missing_detected() -> None:
    schema = SchemaRegistry()
    schema.add_class(ClassDef(id="Sensor"))
    schema.add_class(ClassDef(id="TemperatureSensor", parent_ids=frozenset({"Sensor"})))
    schema.add_required_relation(RequiredRelationConstraint("Sensor", "installedOn"))
    graph = OntologyGraph()
    graph.add_fact("T_OK", "type", "TemperatureSensor")
    graph.add_fact("T_OK", "installedOn", "R1")  # 적격
    graph.add_fact("S_ORPHAN", "type", "TemperatureSensor")  # installedOn 없음 → 위반
    req = [i for i in validate(graph, schema) if i.code == "REQUIRED_MISSING"]
    assert len(req) == 1
    assert req[0].subject == "S_ORPHAN"
    assert req[0].predicate == "installedOn"
    assert req[0].severity == "error"


def test_enum_violation_detected() -> None:
    schema = SchemaRegistry()
    schema.add_class(ClassDef(id="Alarm"))
    schema.add_enum_value(
        EnumValueConstraint("Alarm", "hasSeverity", frozenset({"Low", "High", "Critical"}))
    )
    graph = OntologyGraph()
    graph.add_fact("A_OK", "type", "Alarm")
    graph.add_fact("A_OK", "hasSeverity", "High")  # 허용값
    graph.add_fact("A_BAD", "type", "Alarm")
    graph.add_fact("A_BAD", "hasSeverity", "Criticality999")  # 허용값 아님 → 위반
    enum = [i for i in validate(graph, schema) if i.code == "ENUM_VIOLATION"]
    assert len(enum) == 1
    assert enum[0].subject == "A_BAD"
    assert enum[0].object == "Criticality999"
    assert enum[0].severity == "error"


def test_compatibility_violation_detected() -> None:
    schema = SchemaRegistry()
    schema.add_class(ClassDef(id="TemperatureSensor"))
    schema.add_class(ClassDef(id="TemperatureVariable"))
    schema.add_class(ClassDef(id="PressureVariable"))
    schema.add_compatibility_rule(
        AllowedObjectClassConstraint("TemperatureSensor", "observes", "TemperatureVariable")
    )
    graph = OntologyGraph()
    graph.add_fact("V_OK", "type", "TemperatureVariable")
    graph.add_fact("T1", "type", "TemperatureSensor")
    graph.add_fact("T1", "observes", "V_OK")  # 적격
    graph.add_fact("V_BAD", "type", "PressureVariable")
    graph.add_fact("T2", "type", "TemperatureSensor")
    graph.add_fact("T2", "observes", "V_BAD")  # TemperatureSensor가 PressureVariable observe → 위반
    graph.add_fact("T3", "type", "TemperatureSensor")
    graph.add_fact("T3", "observes", "V_UNTYPED")  # type 없는 object → compat는 skip(6.9 위임)
    compat = [i for i in validate(graph, schema) if i.code == "COMPATIBILITY_VIOLATION"]
    assert len(compat) == 1
    assert compat[0].subject == "T2"
    assert compat[0].object == "V_BAD"
    assert compat[0].severity == "error"


def test_bad_triples_detects_five_intended_error_codes() -> None:
    # 실제 bad_triples.csv가 의도한 5종 오류를 코드별로 모두 검출하는지 검증한다(SSOT 완료기준).
    schema = load_schema(DATA_DIR / "factory_schema.yaml")
    graph = load_facts(DATA_DIR / "bad_triples.csv")
    codes = {i.code for i in validate(graph, schema) if i.severity == "error"}
    expected = {
        "UNKNOWN_RELATION",
        "REQUIRED_MISSING",
        "ENUM_VIOLATION",
        "COMPATIBILITY_VIOLATION",
        "UNKNOWN_INSTANCE",
    }
    assert expected <= codes


def test_normal_data_has_no_validation_errors() -> None:
    # 정상 factory 데이터는 error severity issue가 0이어야 한다(range mismatch 등 warning은 허용).
    schema = load_schema(DATA_DIR / "factory_schema.yaml")
    graph = load_facts(DATA_DIR / "factory_triples.csv")
    errors = [i for i in validate(graph, schema) if i.severity == "error"]
    assert errors == []
