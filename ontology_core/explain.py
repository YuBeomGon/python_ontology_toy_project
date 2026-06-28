"""
ontology_core/explain.py
graph 상에서 start -> target까지의 readable path를 만든다.
start에서 나가는 첫 hop은 임의 relation(센서의 installedOn 같은 attachment)을 허용하고,
이후로는 hierarchy relation(기본 partOf)만 따라간다. BFS 최단 경로이며 결정적이다.
"""

from collections import deque

from ontology_core.graph import OntologyGraph

# 계층 traversal의 기본 relation. query 모듈과 동일한 도메인 어휘다.
DEFAULT_HIERARCHY_RELATION = "partOf"


def explain_path(
    graph: OntologyGraph,
    start: str,
    target: str,
    relation: str = DEFAULT_HIERARCHY_RELATION,
) -> list[str]:
    # start->target 최단 경로를 'subject predicate object' 문자열 리스트로 반환한다.
    # 경로가 없으면 빈 리스트를 반환한다.
    queue: deque[tuple[str, list[str]]] = deque([(start, [])])
    visited: set[str] = {start}
    while queue:
        node, path = queue.popleft()
        for predicate, obj in _out_edges(graph, node, relation, is_start=node == start):
            edge = f"{node} {predicate} {obj}"
            if obj == target:
                return [*path, edge]
            if obj not in visited:
                visited.add(obj)
                queue.append((obj, [*path, edge]))
    return []


def _out_edges(
    graph: OntologyGraph, node: str, relation: str, is_start: bool
) -> list[tuple[str, str]]:
    # 결정적 순서를 위해 정렬한다. start의 첫 hop만 임의 relation(iri object)을 허용한다.
    if is_start:
        return sorted(
            (fact.predicate, fact.object)
            for fact in graph.query(subject=node)
            if fact.object_type == "iri"
        )
    return sorted((relation, obj) for obj in graph.objects(node, relation))
