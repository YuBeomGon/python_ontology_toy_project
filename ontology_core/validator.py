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


def _check_unknown_instances(
    graph: OntologyGraph, schema: SchemaRegistry
) -> list[ValidationIssue]:
    # 어디에도 정의되지 않은(주어로 등장하지 않고 class도 아닌) iri object 참조를 검출한다.
    # design 6.1의 unknown symbol 검사 중 instance 참조에 해당한다.
    known = {fact.subject for fact in graph.query()} | set(schema.classes)
    issues: list[ValidationIssue] = []
    for fact in graph.query():
        if fact.predicate in BUILTIN_PREDICATES:
            continue
        if fact.object_type != "iri":
            continue
        if fact.object in known:
            continue
        issues.append(
            ValidationIssue(
                severity="error",
                code="UNKNOWN_INSTANCE",
                message=f"object '{fact.object}'은(는) 정의되지 않은 instance입니다.",
                subject=fact.subject,
                predicate=fact.predicate,
                object=fact.object,
            )
        )
    return issues


def _type_index(graph: OntologyGraph) -> dict[str, set[str]]:
    # 각 entity가 명시적으로 가진 type(class) 집합. domain/range 검사가 공유한다.
    index: dict[str, set[str]] = {}
    for fact in graph.query(predicate="type"):
        index.setdefault(fact.subject, set()).add(fact.object)
    return index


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


def _check_domain(graph: OntologyGraph, schema: SchemaRegistry) -> list[ValidationIssue]:
    # domain relation의 subject type이 relation domain과 subclass 호환되는지 검사한다.
    # type 정보가 없는 subject는 판단하지 않는다(skip). built-in predicate는 제외한다.
    issues: list[ValidationIssue] = []
    types = _type_index(graph)
    for fact in graph.query():
        if fact.predicate in BUILTIN_PREDICATES:
            continue
        rel = schema.get_relation(fact.predicate)
        if rel is None or rel.domain is None:
            continue
        subj_types = types.get(fact.subject)
        if not subj_types:
            continue
        if any(schema.is_subclass_of(t, rel.domain) for t in subj_types):
            continue
        issues.append(
            ValidationIssue(
                severity="error",
                code="DOMAIN_MISMATCH",
                message=(
                    f"relation '{fact.predicate}'의 domain={rel.domain}과 "
                    f"subject type({sorted(subj_types)})이 호환되지 않습니다."
                ),
                subject=fact.subject,
                predicate=fact.predicate,
                object=fact.object,
            )
        )
    return issues


def _check_range(graph: OntologyGraph, schema: SchemaRegistry) -> list[ValidationIssue]:
    # range relation의 iri object type이 relation range와 subclass 호환되는지 검사한다.
    # range 위반은 정상 데이터도 관용하는 soft 위반이라 warning으로 둔다(SSOT: 정상 데이터 error 0).
    # literal object와 type이 없는 object는 skip한다. built-in predicate는 제외한다.
    issues: list[ValidationIssue] = []
    types = _type_index(graph)
    for fact in graph.query():
        if fact.predicate in BUILTIN_PREDICATES:
            continue
        if fact.object_type != "iri":
            continue
        rel = schema.get_relation(fact.predicate)
        if rel is None or rel.range is None:
            continue
        obj_types = types.get(fact.object)
        if not obj_types:
            continue
        if any(schema.is_subclass_of(t, rel.range) for t in obj_types):
            continue
        issues.append(
            ValidationIssue(
                severity="warning",
                code="RANGE_MISMATCH",
                message=(
                    f"relation '{fact.predicate}'의 range={rel.range}과 "
                    f"object type({sorted(obj_types)})이 호환되지 않습니다."
                ),
                subject=fact.subject,
                predicate=fact.predicate,
                object=fact.object,
            )
        )
    return issues


def _check_required_relations(
    graph: OntologyGraph, schema: SchemaRegistry
) -> list[ValidationIssue]:
    # target_class 인스턴스가 필수 relation을 min_count개 이상 갖는지 검사한다.
    issues: list[ValidationIssue] = []
    types = _type_index(graph)
    for constraint in schema.required_relations:
        for subject, subj_types in types.items():
            if not any(schema.is_subclass_of(t, constraint.target_class) for t in subj_types):
                continue
            if len(graph.objects(subject, constraint.predicate)) >= constraint.min_count:
                continue
            issues.append(
                ValidationIssue(
                    severity="error",
                    code="REQUIRED_MISSING",
                    message=(
                        f"required relation '{constraint.predicate}'이(가) "
                        f"'{subject}'({constraint.target_class})에 "
                        f"최소 {constraint.min_count}개 필요합니다."
                    ),
                    subject=subject,
                    predicate=constraint.predicate,
                )
            )
    return issues


def _check_enum_values(graph: OntologyGraph, schema: SchemaRegistry) -> list[ValidationIssue]:
    # target_class 인스턴스의 predicate 값이 allowed_values 안에 있는지 검사한다.
    issues: list[ValidationIssue] = []
    types = _type_index(graph)
    for constraint in schema.enum_values:
        for subject, subj_types in types.items():
            if not any(schema.is_subclass_of(t, constraint.target_class) for t in subj_types):
                continue
            for value in graph.objects(subject, constraint.predicate):
                if value in constraint.allowed_values:
                    continue
                issues.append(
                    ValidationIssue(
                        severity="error",
                        code="ENUM_VIOLATION",
                        message=(
                            f"'{subject}'의 '{constraint.predicate}' 값 "
                            f"'{value}'은(는) 허용값이 아닙니다."
                        ),
                        subject=subject,
                        predicate=constraint.predicate,
                        object=value,
                    )
                )
    return issues


def _check_compatibility(
    graph: OntologyGraph, schema: SchemaRegistry
) -> list[ValidationIssue]:
    # subject_class 인스턴스가 predicate로 연결한 object가 object_class와 호환되는지 검사한다.
    # type이 없는 object는 unknown-instance 검사에 위임하고 여기서는 skip한다.
    issues: list[ValidationIssue] = []
    types = _type_index(graph)
    for constraint in schema.compatibility_rules:
        for subject, subj_types in types.items():
            if not any(schema.is_subclass_of(t, constraint.subject_class) for t in subj_types):
                continue
            for obj in graph.objects(subject, constraint.predicate):
                obj_types = types.get(obj)
                if not obj_types:
                    continue
                if any(schema.is_subclass_of(t, constraint.object_class) for t in obj_types):
                    continue
                issues.append(
                    ValidationIssue(
                        severity="error",
                        code="COMPATIBILITY_VIOLATION",
                        message=(
                            f"'{subject}'({constraint.subject_class})의 "
                            f"'{constraint.predicate}' object '{obj}'은(는) "
                            f"{constraint.object_class}이어야 합니다."
                        ),
                        subject=subject,
                        predicate=constraint.predicate,
                        object=obj,
                    )
                )
    return issues


# 실행할 검사 목록. WBS-6.2 이후 개별 check 함수가 여기에 등록된다.
_CHECKS: list[Check] = [
    _check_unknown_relations,
    _check_unknown_classes,
    _check_unknown_instances,
    _check_domain,
    _check_range,
    _check_required_relations,
    _check_enum_values,
    _check_compatibility,
]
