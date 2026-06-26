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
