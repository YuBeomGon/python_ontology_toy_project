"""
tests/test_smoke.py
전체 파이프라인 smoke 테스트 (WBS-11):
schema load -> facts load -> validate -> infer -> query 흐름을 한 번에 검증한다.
"""

from pathlib import Path

from ontology_core.loader import load_facts, load_schema
from ontology_core.query import get_equipment_sensors, get_sensor_context
from ontology_core.reasoner import infer
from ontology_core.validator import validate

DATA_DIR = Path(__file__).resolve().parents[1] / "data"
SENSOR_ID = "T_A01_REACTOR_A01"
EQUIPMENT_ID = "Reactor_A01"


def test_full_pipeline_smoke() -> None:
    # 1. schema load
    schema = load_schema(DATA_DIR / "factory_schema.yaml")
    assert len(schema.classes) > 0
    assert len(schema.relations) > 0

    # 2. facts load
    graph = load_facts(DATA_DIR / "factory_triples.csv")
    assert len(graph.query()) > 0

    # 3. validate: 정상 데이터는 error가 없어야 한다.
    errors = [issue for issue in validate(graph, schema) if issue.severity == "error"]
    assert errors == []

    # 4. infer: 추론 fact를 graph에 반영한다.
    graph.add_facts(infer(graph, schema))
    assert EQUIPMENT_ID in graph.objects(SENSOR_ID, "installedOn")
    assert "Sensor" in graph.objects(SENSOR_ID, "type")  # subclass inference

    # 5. query: sensor context와 equipment sensors 조회가 동작한다.
    context = get_sensor_context(graph, SENSOR_ID)
    assert EQUIPMENT_ID in context["equipment"]
    assert SENSOR_ID in get_equipment_sensors(graph, EQUIPMENT_ID)
