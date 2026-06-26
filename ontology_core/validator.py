"""
ontology_core/validator.py
graph의 fact가 schema(class/relation/constraint)에 부합하는지 검사한다.
validate()는 등록된 check 함수들을 순서대로 실행해 ValidationIssue를 모은다.
개별 검사(unknown/domain/range/required/enum/compatibility)는 후속 작업에서 _CHECKS에 등록한다.
"""

from collections.abc import Callable

from ontology_core.graph import OntologyGraph
from ontology_core.model import BUILTIN_PREDICATES, ValidationIssue
from ontology_core.schema import SchemaRegistry

# 각 check는 (graph, schema)를 받아 위반 사항을 ValidationIssue 목록으로 반환한다.
Check = Callable[[OntologyGraph, SchemaRegistry], list[ValidationIssue]]


def validate(graph: OntologyGraph, schema: SchemaRegistry) -> list[ValidationIssue]:
    # 등록된 모든 check를 실행하고 결과 issue를 순서대로 합친다.
    issues: list[ValidationIssue] = []
    for check in _CHECKS:
        issues.extend(check(graph, schema))
    return issues


def _check_unknown_relations(
    graph: OntologyGraph, schema: SchemaRegistry
) -> list[ValidationIssue]:
    # built-in predicate(type/subClassOf/...)도 아니고 schema에도 없는 relation을 검출한다.
    issues: list[ValidationIssue] = []
    for fact in graph.query():
        if fact.predicate in BUILTIN_PREDICATES:
            continue
        if schema.get_relation(fact.predicate) is not None:
            continue
        issues.append(
            ValidationIssue(
                severity="error",
                code="UNKNOWN_RELATION",
                message=f"미등록 relation '{fact.predicate}'을(를) 사용했습니다.",
                subject=fact.subject,
                predicate=fact.predicate,
                object=fact.object,
            )
        )
    return issues


def _check_unknown_classes(
    graph: OntologyGraph, schema: SchemaRegistry
) -> list[ValidationIssue]:
    # 'X type Class'처럼 class를 선언하는 fact(주어가 이미 등록된 class)는 제외하고,
    # 인스턴스의 type 선언은 object가 등록된 class인지 검사한다.
    issues: list[ValidationIssue] = []
    for fact in graph.query(predicate="type"):
        if schema.get_class(fact.subject) is not None:
            continue
        if schema.get_class(fact.object) is not None:
            continue
        issues.append(
            ValidationIssue(
                severity="error",
                code="UNKNOWN_CLASS",
                message=f"미등록 class '{fact.object}'을(를) type으로 사용했습니다.",
                subject=fact.subject,
                predicate=fact.predicate,
                object=fact.object,
            )
        )
    return issues


# 실행할 검사 목록. WBS-6.2 이후 개별 check 함수가 여기에 등록된다.
_CHECKS: list[Check] = [
    _check_unknown_relations,
    _check_unknown_classes,
]
