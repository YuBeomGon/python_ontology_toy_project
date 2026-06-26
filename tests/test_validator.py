"""
tests/test_validator.py
validator 단위 테스트 (WBS-6).
"""

from ontology_core.graph import OntologyGraph
from ontology_core.model import ClassDef, RelationDef
from ontology_core.schema import SchemaRegistry
from ontology_core.validator import validate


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
