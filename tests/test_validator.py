"""
tests/test_validator.py
validator 단위 테스트 (WBS-6).
"""

from ontology_core.graph import OntologyGraph
from ontology_core.model import RelationDef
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
