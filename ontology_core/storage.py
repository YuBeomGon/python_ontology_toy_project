"""
ontology_core/storage.py
graph fact를 파일로 내보내는 storage export.
CSV는 loader.load_facts가 읽는 subject,predicate,object,object_type,source 형식과 호환된다.
"""

import csv
import json
from collections.abc import Iterable
from pathlib import Path

from ontology_core.graph import OntologyGraph
from ontology_core.loader import load_facts
from ontology_core.model import Fact

# loader.load_facts와 동일한 컬럼 계약. 'object'는 Fact.object 필드에 대응한다.
CSV_FIELDNAMES = ["subject", "predicate", "object", "object_type", "source"]


def import_csv(path: str | Path) -> OntologyGraph:
    # storage API에서 CSV import를 노출하는 wrapper. 파싱 구현은 loader.load_facts 한 곳에 둔다.
    return load_facts(path)


def export_csv(graph: OntologyGraph, path: str | Path) -> None:
    # graph의 모든 fact를 CSV로 저장한다.
    # source가 없으면 빈 문자열로 써서 reload 시 None으로 돌아온다.
    with Path(path).open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=CSV_FIELDNAMES)
        writer.writeheader()
        for fact in _sorted_facts(graph.query()):
            writer.writerow(
                {
                    "subject": fact.subject,
                    "predicate": fact.predicate,
                    "object": fact.object,
                    "object_type": fact.object_type,
                    "source": fact.source or "",
                }
            )


def export_jsonl(graph: OntologyGraph, path: str | Path) -> None:
    # fact 1건당 JSON object 한 줄(JSONL). CSV_FIELDNAMES는 Fact 속성명과 동일하다.
    with Path(path).open("w", encoding="utf-8") as stream:
        for fact in _sorted_facts(graph.query()):
            record = {name: getattr(fact, name) for name in CSV_FIELDNAMES}
            stream.write(json.dumps(record, ensure_ascii=False) + "\n")


def _sorted_facts(facts: Iterable[Fact]) -> list[Fact]:
    # set 기반 graph 저장이라 순서가 비결정적이므로 안정적 출력을 위해 정렬한다.
    return sorted(
        facts,
        key=lambda f: (f.subject, f.predicate, f.object, f.object_type, f.source or ""),
    )
