"""
ontology_core/query.py
graph 위에서 자주 쓰는 high-level 조회 helper.
type 조회, 계층 traversal(parent/child), sensor context 조립을 제공한다.
"""

from ontology_core.graph import OntologyGraph

# 계층 traversal의 기본 relation. 호출자가 다른 부분-전체 관계를 쓰면 인자로 덮어쓴다.
DEFAULT_HIERARCHY_RELATION = "partOf"

# sensor context를 구성하는 relation 술어(schema 어휘). 코드 정책 값이 아니라 도메인 용어다.
SENSOR_EQUIPMENT_RELATION = "installedOn"
SENSOR_VARIABLE_RELATION = "observes"
SENSOR_UNIT_RELATION = "hasUnit"


def get_types(graph: OntologyGraph, entity_id: str) -> set[str]:
    # entity가 가진 type(class) 집합. inference 적용 여부는 호출자 graph 상태에 따른다.
    return graph.objects(entity_id, "type")


def get_all_parents(
    graph: OntologyGraph,
    entity_id: str,
    relation: str = DEFAULT_HIERARCHY_RELATION,
) -> set[str]:
    # relation edge를 정방향(subject->object)으로 따라 도달 가능한 모든 상위 노드.
    return _reachable(graph, entity_id, relation, upward=True)


def get_all_children(
    graph: OntologyGraph,
    entity_id: str,
    relation: str = DEFAULT_HIERARCHY_RELATION,
) -> set[str]:
    # relation edge를 역방향(object->subject)으로 따라 도달 가능한 모든 하위 노드.
    return _reachable(graph, entity_id, relation, upward=False)


def get_sensor_context(graph: OntologyGraph, sensor_id: str) -> dict[str, set[str]]:
    # sensor 한 개를 이해하는 데 필요한 주변 fact를 묶어 반환한다.
    # parents는 설치 설비의 partOf 상위 경로 합집합이다(설비 자신은 제외).
    equipment = graph.objects(sensor_id, SENSOR_EQUIPMENT_RELATION)
    parents: set[str] = set()
    for item in equipment:
        parents |= get_all_parents(graph, item)
    return {
        "types": get_types(graph, sensor_id),
        "equipment": equipment,
        "variable": graph.objects(sensor_id, SENSOR_VARIABLE_RELATION),
        "unit": graph.objects(sensor_id, SENSOR_UNIT_RELATION),
        "parents": parents,
    }


def get_equipment_sensors(graph: OntologyGraph, equipment_id: str) -> set[str]:
    # 설비에 설치된 sensor 집합. sensor -installedOn-> equipment의 역방향 조회다.
    return graph.subjects(SENSOR_EQUIPMENT_RELATION, equipment_id)


def _reachable(
    graph: OntologyGraph,
    start: str,
    relation: str,
    upward: bool,
) -> set[str]:
    # relation을 따라 1 hop 이상 도달 가능한 노드(자기 자신 제외, cycle 안전).
    # upward=True면 상위(objects), False면 하위(subjects) 방향으로 탐색한다.
    step = (
        (lambda node: graph.objects(node, relation))
        if upward
        else (lambda node: graph.subjects(relation, node))
    )
    result: set[str] = set()
    stack: list[str] = list(step(start))
    while stack:
        node = stack.pop()
        if node in result or node == start:
            continue
        result.add(node)
        stack.extend(step(node))
    return result
