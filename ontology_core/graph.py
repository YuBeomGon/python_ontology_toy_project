"""
ontology_core/graph.py
in-memory triple graph. fact 추가(add_fact/add_facts)와 pattern query를 제공한다.
인덱스 기반 조회(objects/subjects/has_fact)와 제거는 후속 작업에서 확장한다.
"""

from collections.abc import Iterable

from ontology_core.model import Fact


class OntologyGraph:
    """triple(fact) 저장소. 동일 fact는 set으로 중복 제거된다."""

    def __init__(self) -> None:
        self._facts: set[Fact] = set()

    def add_fact(
        self,
        subject: str,
        predicate: str,
        object_: str,
        object_type: str = "iri",
        source: str | None = None,
    ) -> None:
        # object_ 인자는 Fact.object 필드로 저장한다(예약어 충돌 회피용 명명).
        self._facts.add(
            Fact(
                subject=subject,
                predicate=predicate,
                object=object_,
                object_type=object_type,
                source=source,
            )
        )

    def add_facts(self, facts: Iterable[Fact]) -> None:
        self._facts.update(facts)

    def query(
        self,
        subject: str | None = None,
        predicate: str | None = None,
        object_: str | None = None,
    ) -> list[Fact]:
        # None인 컴포넌트는 와일드카드로 취급한다.
        result: list[Fact] = []
        for fact in self._facts:
            if subject is not None and fact.subject != subject:
                continue
            if predicate is not None and fact.predicate != predicate:
                continue
            if object_ is not None and fact.object != object_:
                continue
            result.append(fact)
        return result
