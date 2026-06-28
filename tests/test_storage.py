"""
tests/test_storage.py
storage export 단위 테스트 (WBS-9).
"""

import json
from pathlib import Path

from ontology_core.graph import OntologyGraph
from ontology_core.loader import load_facts
from ontology_core.storage import export_csv, export_jsonl, import_csv

CSV_HEADER = "subject,predicate,object,object_type,source"
DATA_DIR = Path(__file__).resolve().parents[1] / "data"


def _sample_graph() -> OntologyGraph:
    graph = OntologyGraph()
    graph.add_fact("T1", "type", "TemperatureSensor", source="generated")
    graph.add_fact("T1", "installedOn", "R1", source="generated")
    graph.add_fact("T1", "hasUnit", "Celsius", object_type="literal")  # source=None
    return graph


def test_export_csv_writes_header_and_columns(tmp_path: Path) -> None:
    out = tmp_path / "out.csv"
    export_csv(_sample_graph(), out)
    lines = out.read_text(encoding="utf-8").splitlines()
    assert lines[0] == CSV_HEADER
    assert len(lines) == 1 + 3  # header + 3 facts


def test_export_csv_roundtrip_preserves_facts(tmp_path: Path) -> None:
    graph = _sample_graph()
    out = tmp_path / "out.csv"
    export_csv(graph, out)
    reloaded = load_facts(out)
    # source=None과 object_type까지 포함해 fact 집합이 그대로 복원되어야 한다.
    assert set(reloaded.query()) == set(graph.query())


def test_import_csv_reads_back_via_storage_api(tmp_path: Path) -> None:
    graph = _sample_graph()
    out = tmp_path / "out.csv"
    export_csv(graph, out)
    # storage API만으로 export -> import round-trip이 가능해야 한다.
    reloaded = import_csv(out)
    assert set(reloaded.query()) == set(graph.query())


def test_export_jsonl_one_object_per_fact(tmp_path: Path) -> None:
    graph = _sample_graph()
    out = tmp_path / "out.jsonl"
    export_jsonl(graph, out)
    lines = out.read_text(encoding="utf-8").splitlines()
    assert len(lines) == len(graph.query())
    # 각 줄은 fact 1건을 표현하는 JSON object여야 한다.
    record = json.loads(lines[0])
    assert set(record) == {"subject", "predicate", "object", "object_type", "source"}


# --- 실데이터 round-trip 회귀 테스트 (WBS-9.4): fact 수와 핵심 fact가 보존되어야 한다 ---


def test_csv_export_real_data_preserves_count_and_key_fact(tmp_path: Path) -> None:
    graph = load_facts(DATA_DIR / "factory_triples.csv")
    out = tmp_path / "factory_out.csv"
    export_csv(graph, out)
    reloaded = load_facts(out)
    # iri/literal/number object_type이 섞인 실데이터가 fact 수까지 그대로 복원된다.
    assert len(reloaded.query()) == len(graph.query())
    assert reloaded.has_fact("T_A01_REACTOR_A01", "installedOn", "Reactor_A01")


def test_jsonl_export_real_data_line_count(tmp_path: Path) -> None:
    graph = load_facts(DATA_DIR / "factory_triples.csv")
    out = tmp_path / "factory_out.jsonl"
    export_jsonl(graph, out)
    assert sum(1 for _ in out.open(encoding="utf-8")) == len(graph.query())
