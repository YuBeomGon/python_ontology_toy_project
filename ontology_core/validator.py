"""
ontology_core/validator.py
graph의 fact가 schema(class/relation/constraint)에 부합하는지 검사한다.
validate()는 등록된 check 함수들을 순서대로 실행해 ValidationIssue를 모은다.
개별 검사(unknown/domain/range/required/enum/compatibility)는 후속 작업에서 _CHECKS에 등록한다.
"""

from collections.abc import Callable

from ontology_core.graph import OntologyGraph
from ontology_core.model import ValidationIssue
from ontology_core.schema import SchemaRegistry

# 각 check는 (graph, schema)를 받아 위반 사항을 ValidationIssue 목록으로 반환한다.
Check = Callable[[OntologyGraph, SchemaRegistry], list[ValidationIssue]]

# 실행할 검사 목록. WBS-6.2 이후 개별 check 함수가 여기에 등록된다.
_CHECKS: list[Check] = []


def validate(graph: OntologyGraph, schema: SchemaRegistry) -> list[ValidationIssue]:
    # 등록된 모든 check를 실행하고 결과 issue를 순서대로 합친다.
    issues: list[ValidationIssue] = []
    for check in _CHECKS:
        issues.extend(check(graph, schema))
    return issues
