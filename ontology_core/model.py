"""
ontology_core/model.py
온톨로지 핵심 DTO: ClassDef, RelationDef, Fact, ValidationIssue (frozen dataclass).
지식은 이 데이터 구조로 표현하고, 로직(graph/schema/validator/reasoner)은 별도 모듈이 담당한다.
"""

from dataclasses import dataclass

# 구조적(built-in) predicate 정책. 도메인 relation이 아니라 graph 구조를 표현한다.
# validator는 unknown-relation 검사에서 이들을 제외하고, reasoner는 type/subClassOf 추론에 사용한다.
BUILTIN_PREDICATES: frozenset[str] = frozenset({"type", "subClassOf", "domain", "range"})


@dataclass(frozen=True)
class ClassDef:
    """클래스 정의. parent_ids로 subclass 계층을 표현한다."""

    id: str
    label: str | None = None
    parent_ids: frozenset[str] = frozenset()
    description: str | None = None


@dataclass(frozen=True)
class RelationDef:
    """관계(predicate) 정의. domain/range와 inverse/transitive/symmetric 성질을 담는다."""

    id: str
    domain: str | None = None
    range: str | None = None
    inverse_of: str | None = None
    transitive: bool = False
    symmetric: bool = False
    functional: bool = False
    description: str | None = None


@dataclass(frozen=True)
class Fact:
    """하나의 triple. object 컬럼은 예약어와 충돌하지 않도록 코드 내부에서 object_로 다룬다."""

    subject: str
    predicate: str
    object: str
    object_type: str = "iri"
    source: str | None = None


@dataclass(frozen=True)
class ValidationIssue:
    """검증 결과 1건. severity는 error|warning, code는 DOMAIN_MISMATCH 등 기계 판별용 코드."""

    severity: str
    code: str
    message: str
    subject: str | None = None
    predicate: str | None = None
    object: str | None = None


@dataclass(frozen=True)
class RequiredRelationConstraint:
    """특정 class 인스턴스가 predicate를 최소 min_count개 가져야 한다는 제약."""

    target_class: str
    predicate: str
    min_count: int = 1
    max_count: int | None = None


@dataclass(frozen=True)
class AllowedObjectClassConstraint:
    """subject_class가 predicate로 연결할 수 있는 object class를 제한하는 호환성 규칙."""

    subject_class: str
    predicate: str
    object_class: str


@dataclass(frozen=True)
class EnumValueConstraint:
    """특정 class의 predicate 값이 allowed_values 집합 안에 있어야 한다는 제약."""

    target_class: str
    predicate: str
    allowed_values: frozenset[str]
