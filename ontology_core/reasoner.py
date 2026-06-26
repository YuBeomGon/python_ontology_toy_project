"""
ontology_core/reasoner.py
materialization 방식 reasoner. infer()는 등록된 추론 규칙을 실행해
graph에 아직 없는 새 triple만 모아 반환한다(호출자가 add_facts로 graph에 반영).
개별 규칙(subclass/inverse/transitive/symmetric)은 후속 작업에서 _RULES에 등록한다.
"""

from collections.abc import Callable

from ontology_core.graph import OntologyGraph
from ontology_core.model import Fact
from ontology_core.schema import SchemaRegistry

# 각 rule은 (graph, schema)를 받아 추론된 Fact 목록을 반환한다.
Rule = Callable[[OntologyGraph, SchemaRegistry], list[Fact]]


def infer(graph: OntologyGraph, schema: SchemaRegistry) -> list[Fact]:
    # 등록된 규칙을 실행하고, graph에 이미 있는 triple 및 규칙 간 중복은 제외한 새 fact만 반환한다.
    inferred: list[Fact] = []
    seen: set[tuple[str, str, str]] = set()
    for rule in _RULES:
        for fact in rule(graph, schema):
            key = (fact.subject, fact.predicate, fact.object)
            if key in seen or graph.has_fact(*key):
                continue
            seen.add(key)
            inferred.append(fact)
    return inferred


def _infer_subclass_types(graph: OntologyGraph, schema: SchemaRegistry) -> list[Fact]:
    # 'X type C'마다 C의 모든 상위 class S에 대해 'X type S'를 추론한다.
    inferred: list[Fact] = []
    for fact in graph.query(predicate="type"):
        for superclass in schema.get_all_superclasses(fact.object):
            inferred.append(
                Fact(
                    subject=fact.subject,
                    predicate="type",
                    object=superclass,
                    object_type="iri",
                    source="inferred:subclass",
                )
            )
    return inferred


def _infer_inverse_relations(graph: OntologyGraph, schema: SchemaRegistry) -> list[Fact]:
    # 'S P O'에서 P의 inverse_of=Q가 있으면 'O Q S'를 추론한다(iri object만 대상).
    inferred: list[Fact] = []
    for fact in graph.query():
        if fact.object_type != "iri":
            continue
        rel = schema.get_relation(fact.predicate)
        if rel is None or rel.inverse_of is None:
            continue
        inferred.append(
            Fact(
                subject=fact.object,
                predicate=rel.inverse_of,
                object=fact.subject,
                object_type="iri",
                source="inferred:inverse",
            )
        )
    return inferred


def _infer_transitive_relations(graph: OntologyGraph, schema: SchemaRegistry) -> list[Fact]:
    # transitive relation마다 transitive closure를 계산해 다중 hop edge를 추론한다.
    inferred: list[Fact] = []
    for rel in schema.relations.values():
        if not rel.transitive:
            continue
        edges: dict[str, set[str]] = {}
        for fact in graph.query(predicate=rel.id):
            edges.setdefault(fact.subject, set()).add(fact.object)
        for start in edges:
            inferred.extend(
                Fact(
                    subject=start,
                    predicate=rel.id,
                    object=target,
                    object_type="iri",
                    source="inferred:transitive",
                )
                for target in _reachable(start, edges)
            )
    return inferred


def _reachable(start: str, edges: dict[str, set[str]]) -> set[str]:
    # start에서 edges를 따라 1 hop 이상 도달 가능한 노드(자기 자신 제외, cycle 안전).
    result: set[str] = set()
    stack: list[str] = list(edges.get(start, ()))
    while stack:
        node = stack.pop()
        if node in result or node == start:
            continue
        result.add(node)
        stack.extend(edges.get(node, ()))
    return result


def _infer_symmetric_relations(graph: OntologyGraph, schema: SchemaRegistry) -> list[Fact]:
    # symmetric relation 'S P O'에서 역방향 'O P S'를 추론한다(iri object만 대상).
    inferred: list[Fact] = []
    for fact in graph.query():
        if fact.object_type != "iri":
            continue
        rel = schema.get_relation(fact.predicate)
        if rel is None or not rel.symmetric:
            continue
        inferred.append(
            Fact(
                subject=fact.object,
                predicate=fact.predicate,
                object=fact.subject,
                object_type="iri",
                source="inferred:symmetric",
            )
        )
    return inferred


# 실행할 추론 규칙. WBS-7.2 이후 개별 rule이 여기에 등록된다.
_RULES: list[Rule] = [
    _infer_subclass_types,
    _infer_inverse_relations,
    _infer_transitive_relations,
    _infer_symmetric_relations,
]
