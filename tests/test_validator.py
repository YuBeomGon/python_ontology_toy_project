"""
tests/test_validator.py
validator 단위 테스트 (WBS-6).
"""

from ontology_core.graph import OntologyGraph
from ontology_core.schema import SchemaRegistry
from ontology_core.validator import validate


def test_validate_returns_list() -> None:
    # entrypoint 계약: (graph, schema)를 받아 list[ValidationIssue]를 반환한다.
    issues = validate(OntologyGraph(), SchemaRegistry())
    assert isinstance(issues, list)
    assert issues == []
