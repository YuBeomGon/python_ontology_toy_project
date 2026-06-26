"""
tests/test_acceptance.py
docs/SSOT.md 10절 완료기준을 pytest로 표현한 진척 스코어보드.
미구현 기준은 xfail로 등록해 빌드를 green으로 유지하고,
루프(/next-wbs)가 구현하면 해당 @XFAIL 마커를 제거해 실제 게이트로 승격한다.
"""

from pathlib import Path

import pytest

DATA_DIR = Path(__file__).resolve().parents[1] / "data"

XFAIL = pytest.mark.xfail(
    reason="ontology_core 미구현 - 루프가 구현하며 xfail 제거", strict=False
)


def test_package_imports() -> None:
    import ontology_core

    assert ontology_core.__version__


@XFAIL
def test_schema_loads_classes_and_relations() -> None:
    from ontology_core.loader import load_schema

    schema = load_schema(DATA_DIR / "factory_schema.yaml")
    assert len(schema.classes) == 29
    assert len(schema.relations) == 22


@XFAIL
def test_factory_triples_load_count() -> None:
    from ontology_core.loader import load_facts

    graph = load_facts(DATA_DIR / "factory_triples.csv")
    assert len(graph.query()) == 1242


@XFAIL
def test_bad_triples_load_count() -> None:
    from ontology_core.loader import load_facts

    graph = load_facts(DATA_DIR / "bad_triples.csv")
    assert len(graph.query()) == 20


@XFAIL
def test_normal_data_has_no_validation_errors() -> None:
    from ontology_core.loader import load_facts, load_schema
    from ontology_core.validator import validate

    schema = load_schema(DATA_DIR / "factory_schema.yaml")
    graph = load_facts(DATA_DIR / "factory_triples.csv")
    errors = [i for i in validate(graph, schema) if i.severity == "error"]
    assert errors == []


@XFAIL
def test_bad_data_detects_at_least_five_error_codes() -> None:
    from ontology_core.loader import load_facts, load_schema
    from ontology_core.validator import validate

    schema = load_schema(DATA_DIR / "factory_schema.yaml")
    graph = load_facts(DATA_DIR / "bad_triples.csv")
    codes = {i.code for i in validate(graph, schema) if i.severity == "error"}
    assert len(codes) >= 5


@XFAIL
def test_subclass_type_inference() -> None:
    from ontology_core.loader import load_facts, load_schema
    from ontology_core.reasoner import infer

    schema = load_schema(DATA_DIR / "factory_schema.yaml")
    graph = load_facts(DATA_DIR / "factory_triples.csv")
    graph.add_facts(infer(graph, schema))
    assert "Sensor" in graph.objects("T_A01_REACTOR_A01", "type")


@XFAIL
def test_inverse_relation_inference() -> None:
    from ontology_core.loader import load_facts, load_schema
    from ontology_core.reasoner import infer

    schema = load_schema(DATA_DIR / "factory_schema.yaml")
    graph = load_facts(DATA_DIR / "factory_triples.csv")
    graph.add_facts(infer(graph, schema))
    assert graph.has_fact("Reactor_A01", "hasSensor", "T_A01_REACTOR_A01")


@XFAIL
def test_transitive_relation_inference() -> None:
    from ontology_core.loader import load_facts, load_schema
    from ontology_core.reasoner import infer

    schema = load_schema(DATA_DIR / "factory_schema.yaml")
    graph = load_facts(DATA_DIR / "factory_triples.csv")
    graph.add_facts(infer(graph, schema))
    assert "Factory_01" in graph.objects("Reactor_A01", "partOf")


@XFAIL
def test_symmetric_relation_inference() -> None:
    from ontology_core.loader import load_facts, load_schema
    from ontology_core.reasoner import infer

    schema = load_schema(DATA_DIR / "factory_schema.yaml")
    graph = load_facts(DATA_DIR / "factory_triples.csv")
    graph.add_facts(infer(graph, schema))
    assert graph.has_fact("Pump_A01", "connectedTo", "Reactor_A01")


@XFAIL
def test_sensor_context() -> None:
    from ontology_core.loader import load_facts
    from ontology_core.query import get_sensor_context

    graph = load_facts(DATA_DIR / "factory_triples.csv")
    ctx = get_sensor_context(graph, "T_A01_REACTOR_A01")
    assert "Reactor_A01" in ctx["equipment"]


@XFAIL
def test_equipment_sensors() -> None:
    from ontology_core.loader import load_facts, load_schema
    from ontology_core.query import get_equipment_sensors
    from ontology_core.reasoner import infer

    schema = load_schema(DATA_DIR / "factory_schema.yaml")
    graph = load_facts(DATA_DIR / "factory_triples.csv")
    graph.add_facts(infer(graph, schema))
    assert "T_A01_REACTOR_A01" in get_equipment_sensors(graph, "Reactor_A01")


@XFAIL
def test_csv_export_roundtrip(tmp_path: Path) -> None:
    from ontology_core.loader import load_facts
    from ontology_core.storage import export_csv

    graph = load_facts(DATA_DIR / "factory_triples.csv")
    out = tmp_path / "out.csv"
    export_csv(graph, out)
    reloaded = load_facts(out)
    assert len(reloaded.query()) == len(graph.query())


@XFAIL
def test_jsonl_export(tmp_path: Path) -> None:
    from ontology_core.loader import load_facts
    from ontology_core.storage import export_jsonl

    graph = load_facts(DATA_DIR / "factory_triples.csv")
    out = tmp_path / "out.jsonl"
    export_jsonl(graph, out)
    assert sum(1 for _ in out.open()) == len(graph.query())
