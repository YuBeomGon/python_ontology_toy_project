"""
ontology_core/query.py
graph 위에서 자주 쓰는 high-level 조회 helper.
get_types/get_all_parents로 시작하고, child traversal과 sensor context 등은 후속 작업에서 추가한다.
"""

from ontology_core.graph import OntologyGraph

# 계층 traversal의 기본 relation. 호출자가 다른 부분-전체 관계를 쓰면 인자로 덮어쓴다.
DEFAULT_HIERARCHY_RELATION = "partOf"


def get_types(graph: OntologyGraph, entity_id: str) -> set[str]:
    # entity가 가진 type(class) 집합. inference 적용 여부는 호출자 graph 상태에 따른다.
    return graph.objects(entity_id, "type")


def get_all_parents(
    graph: OntologyGraph,
    entity_id: str,
    relation: str = DEFAULT_HIERARCHY_RELATION,
) -> set[str]:
    # relation edge를 따라 도달 가능한 모든 상위 노드(자기 자신 제외, cycle 안전).
    parents: set[str] = set()
    stack: list[str] = list(graph.objects(entity_id, relation))
    while stack:
        node = stack.pop()
        if node in parents or node == entity_id:
            continue
        parents.add(node)
        stack.extend(graph.objects(node, relation))
    return parents
