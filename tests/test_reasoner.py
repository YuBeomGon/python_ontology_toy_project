"""
tests/test_reasoner.py
reasoner 단위 테스트 (WBS-7).
"""

from ontology_core.graph import OntologyGraph
from ontology_core.reasoner import infer
from ontology_core.schema import SchemaRegistry


def test_infer_returns_list() -> None:
    # entrypoint 계약: (graph, schema)를 받아 추론된 fact list를 반환한다.
    inferred = infer(OntologyGraph(), SchemaRegistry())
    assert isinstance(inferred, list)
    assert inferred == []
