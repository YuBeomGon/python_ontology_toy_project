"""
examples/load_factory.py
factory schema와 facts를 로딩해 규모를 요약 출력하는 실행 예제.
data 경로는 저장소 구조 기준으로 스크립트 위치에서 해석한다.
"""

from pathlib import Path

from ontology_core.loader import load_facts, load_schema

DATA_DIR = Path(__file__).resolve().parents[1] / "data"


def main() -> None:
    schema = load_schema(DATA_DIR / "factory_schema.yaml")
    graph = load_facts(DATA_DIR / "factory_triples.csv")
    print(f"classes={len(schema.classes)} relations={len(schema.relations)}")
    print(f"facts={len(graph.query())}")


if __name__ == "__main__":
    main()
