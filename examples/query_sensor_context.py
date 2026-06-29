"""
examples/query_sensor_context.py
canonical 센서의 context(타입/설비/변수/단위/상위 경로)를 조회해 출력하는 실행 예제.
inference를 적용한 graph 위에서 조회한다. data 경로는 스크립트 위치 기준으로 해석한다.
"""

from pathlib import Path

from ontology_core.loader import load_facts, load_schema
from ontology_core.query import get_sensor_context
from ontology_core.reasoner import infer

DATA_DIR = Path(__file__).resolve().parents[1] / "data"
SENSOR_ID = "T_A01_REACTOR_A01"


def main() -> None:
    schema = load_schema(DATA_DIR / "factory_schema.yaml")
    graph = load_facts(DATA_DIR / "factory_triples.csv")
    graph.add_facts(infer(graph, schema))
    context = get_sensor_context(graph, SENSOR_ID)
    print(f"sensor={SENSOR_ID}")
    for field in ("types", "equipment", "variable", "unit", "parents"):
        print(f"{field}: {', '.join(sorted(context[field]))}")


if __name__ == "__main__":
    main()
