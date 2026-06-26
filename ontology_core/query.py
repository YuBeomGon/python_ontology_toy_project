"""
ontology_core/query.py
graph 위에서 자주 쓰는 high-level 조회 helper.
get_types로 시작하고, parent/child traversal과 sensor context 등은 후속 작업에서 추가한다.
"""

from ontology_core.graph import OntologyGraph


def get_types(graph: OntologyGraph, entity_id: str) -> set[str]:
    # entity가 가진 type(class) 집합. inference 적용 여부는 호출자 graph 상태에 따른다.
    return graph.objects(entity_id, "type")
