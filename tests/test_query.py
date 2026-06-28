"""
tests/test_query.py
query helper 단위 테스트 (WBS-8).
합성 그래프 단위 테스트와, docs/design 8장 추천 query 예시를
실데이터로 고정하는 회귀 테스트를 함께 둔다.
"""

from pathlib import Path

from ontology_core.explain import explain_path
from ontology_core.graph import OntologyGraph
from ontology_core.loader import load_facts
from ontology_core.query import (
    get_all_children,
    get_all_parents,
    get_equipment_sensors,
    get_sensor_context,
    get_types,
)

DATA_DIR = Path(__file__).resolve().parents[1] / "data"
# docs/design 8장에서 anchor로 쓰는 canonical sensor/equipment id.
DOC_SENSOR = "T_A01_REACTOR_A01"
DOC_EQUIPMENT = "Reactor_A01"
DOC_FACTORY = "Factory_01"


def test_get_types() -> None:
    graph = OntologyGraph()
    graph.add_fact("T1", "type", "TemperatureSensor")
    graph.add_fact("T1", "type", "Sensor")
    graph.add_fact("T1", "installedOn", "R1")
    assert get_types(graph, "T1") == {"TemperatureSensor", "Sensor"}
    assert get_types(graph, "Unknown") == set()


def test_get_all_parents() -> None:
    graph = OntologyGraph()
    graph.add_fact("Pump", "partOf", "Unit")
    graph.add_fact("Unit", "partOf", "Line")
    graph.add_fact("Line", "partOf", "Factory")
    assert get_all_parents(graph, "Pump") == {"Unit", "Line", "Factory"}
    assert get_all_parents(graph, "Factory") == set()


def test_get_all_children() -> None:
    graph = OntologyGraph()
    graph.add_fact("Pump", "partOf", "Unit")
    graph.add_fact("Unit", "partOf", "Line")
    graph.add_fact("Line", "partOf", "Factory")
    assert get_all_children(graph, "Factory") == {"Line", "Unit", "Pump"}
    assert get_all_children(graph, "Pump") == set()


def test_get_sensor_context() -> None:
    graph = OntologyGraph()
    graph.add_fact("T1", "type", "TemperatureSensor")
    graph.add_fact("T1", "installedOn", "R1")
    graph.add_fact("T1", "observes", "R1_Temperature")
    graph.add_fact("T1", "hasUnit", "Celsius")
    graph.add_fact("R1", "partOf", "Line1")
    graph.add_fact("Line1", "partOf", "Factory")
    ctx = get_sensor_context(graph, "T1")
    assert ctx["types"] == {"TemperatureSensor"}
    assert ctx["equipment"] == {"R1"}
    assert ctx["variable"] == {"R1_Temperature"}
    assert ctx["unit"] == {"Celsius"}
    assert ctx["parents"] == {"Line1", "Factory"}


def test_get_equipment_sensors() -> None:
    graph = OntologyGraph()
    graph.add_fact("T1", "installedOn", "R1")
    graph.add_fact("P1", "installedOn", "R1")
    graph.add_fact("F1", "installedOn", "OtherEquipment")
    assert get_equipment_sensors(graph, "R1") == {"T1", "P1"}
    assert get_equipment_sensors(graph, "Unknown") == set()


# --- docs/design 8장 추천 query 예시를 실데이터로 고정하는 회귀 테스트 (WBS-8.7) ---


def test_documented_sensor_context() -> None:
    # design 8.2: canonical sensor의 type/equipment/variable/unit/parents 예시.
    graph = load_facts(DATA_DIR / "factory_triples.csv")
    ctx = get_sensor_context(graph, DOC_SENSOR)
    assert ctx["types"] == {"TemperatureSensor"}
    assert ctx["equipment"] == {DOC_EQUIPMENT}
    assert ctx["variable"] == {"Reactor_A01_Temperature"}
    assert ctx["unit"] == {"Celsius"}
    # 설치 설비의 partOf 상위 경로가 factory까지 닿는다.
    assert {"Unit_A_Reaction", "Line_A", DOC_FACTORY} <= ctx["parents"]


def test_documented_equipment_sensors() -> None:
    # design Test 데이터: Reactor_A01에는 온도/압력/유량/진동 4종 센서가 붙는다.
    graph = load_facts(DATA_DIR / "factory_triples.csv")
    assert get_equipment_sensors(graph, DOC_EQUIPMENT) == {
        "T_A01_REACTOR_A01",
        "P_A01_REACTOR_A01",
        "F_A01_REACTOR_A01",
        "V_A01_REACTOR_A01",
    }


def test_documented_explain_path() -> None:
    # design 8.3에 명시된 sensor -> factory readable path 예시와 정확히 일치해야 한다.
    graph = load_facts(DATA_DIR / "factory_triples.csv")
    assert explain_path(graph, DOC_SENSOR, DOC_FACTORY) == [
        f"{DOC_SENSOR} installedOn {DOC_EQUIPMENT}",
        f"{DOC_EQUIPMENT} partOf Unit_A_Reaction",
        "Unit_A_Reaction partOf Line_A",
        f"Line_A partOf {DOC_FACTORY}",
    ]
