"""
tests/test_reasoner.py
reasoner 단위 테스트 (WBS-7).
"""

from ontology_core.graph import OntologyGraph
from ontology_core.model import ClassDef, RelationDef
from ontology_core.reasoner import infer
from ontology_core.schema import SchemaRegistry


def test_infer_returns_list() -> None:
    # entrypoint 계약: (graph, schema)를 받아 추론된 fact list를 반환한다.
    inferred = infer(OntologyGraph(), SchemaRegistry())
    assert isinstance(inferred, list)
    assert inferred == []


def _hierarchy_schema() -> SchemaRegistry:
    schema = SchemaRegistry()
    schema.add_class(ClassDef(id="Thing"))
    schema.add_class(ClassDef(id="Asset", parent_ids=frozenset({"Thing"})))
    schema.add_class(ClassDef(id="Sensor", parent_ids=frozenset({"Asset"})))
    schema.add_class(ClassDef(id="TemperatureSensor", parent_ids=frozenset({"Sensor"})))
    return schema


def test_subclass_type_inference() -> None:
    schema = _hierarchy_schema()
    graph = OntologyGraph()
    graph.add_fact("T1", "type", "TemperatureSensor")
    graph.add_facts(infer(graph, schema))
    types = graph.objects("T1", "type")
    assert {"Sensor", "Asset", "Thing"} <= types


def test_inverse_relation_inference() -> None:
    schema = SchemaRegistry()
    schema.add_relation(
        RelationDef(id="installedOn", domain="Sensor", range="Equipment", inverse_of="hasSensor")
    )
    graph = OntologyGraph()
    graph.add_fact("T1", "installedOn", "R1")
    graph.add_facts(infer(graph, schema))
    assert graph.has_fact("R1", "hasSensor", "T1")


def test_transitive_relation_inference() -> None:
    schema = SchemaRegistry()
    schema.add_relation(RelationDef(id="partOf", domain="Asset", range="Asset", transitive=True))
    graph = OntologyGraph()
    graph.add_fact("Pump", "partOf", "Unit")
    graph.add_fact("Unit", "partOf", "Line")
    graph.add_fact("Line", "partOf", "Factory")
    graph.add_facts(infer(graph, schema))
    assert graph.has_fact("Pump", "partOf", "Line")
    assert graph.has_fact("Pump", "partOf", "Factory")
    assert graph.has_fact("Unit", "partOf", "Factory")


def test_symmetric_relation_inference() -> None:
    schema = SchemaRegistry()
    schema.add_relation(
        RelationDef(id="connectedTo", domain="Equipment", range="Equipment", symmetric=True)
    )
    graph = OntologyGraph()
    graph.add_fact("Pump", "connectedTo", "Valve")
    graph.add_facts(infer(graph, schema))
    assert graph.has_fact("Valve", "connectedTo", "Pump")


def test_inference_source_policy() -> None:
    # 모든 추론 fact의 source는 'inferred:<rule>' 형식이어야 한다(design 7절 정책).
    schema = SchemaRegistry()
    schema.add_class(ClassDef(id="Asset"))
    schema.add_class(ClassDef(id="Sensor", parent_ids=frozenset({"Asset"})))
    schema.add_relation(
        RelationDef(id="installedOn", domain="Sensor", range="Asset", inverse_of="hasSensor")
    )
    schema.add_relation(RelationDef(id="partOf", domain="Asset", range="Asset", transitive=True))
    schema.add_relation(
        RelationDef(id="connectedTo", domain="Asset", range="Asset", symmetric=True)
    )
    graph = OntologyGraph()
    graph.add_fact("S1", "type", "Sensor")  # subclass → S1 type Asset
    graph.add_fact("S1", "installedOn", "E1")  # inverse → E1 hasSensor S1
    graph.add_fact("E1", "partOf", "E2")
    graph.add_fact("E2", "partOf", "E3")  # transitive → E1 partOf E3
    graph.add_fact("E1", "connectedTo", "E4")  # symmetric → E4 connectedTo E1
    inferred = infer(graph, schema)
    assert inferred
    assert all(f.source is not None and f.source.startswith("inferred:") for f in inferred)
    assert {f.source for f in inferred} == {
        "inferred:subclass",
        "inferred:inverse",
        "inferred:transitive",
        "inferred:symmetric",
    }


def test_infer_does_not_duplicate_existing_facts() -> None:
    # entrypoint는 graph에 이미 있는 triple을 다시 추론하지 않는다.
    schema = SchemaRegistry()
    schema.add_relation(
        RelationDef(id="connectedTo", domain="Asset", range="Asset", symmetric=True)
    )
    graph = OntologyGraph()
    graph.add_fact("X", "connectedTo", "Y")
    graph.add_fact("Y", "connectedTo", "X")  # 양방향이 이미 존재 → 새로 추론할 것 없음
    assert infer(graph, schema) == []
