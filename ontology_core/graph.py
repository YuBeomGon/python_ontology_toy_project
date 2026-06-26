"""
ontology_core/graph.py
in-memory triple graph. fact 추가(add_fact/add_facts), pattern query,
그리고 spo/pos 인덱스 기반 조회(objects/subjects/has_fact)를 제공한다.
fact 제거는 후속 작업에서 확장한다.
"""

from collections.abc import Iterable

from ontology_core.model import Fact


class OntologyGraph:
    """triple(fact) 저장소. 동일 fact는 중복 제거되고, spo/pos 인덱스로 빠르게 조회한다."""

    def __init__(self) -> None:
        self._facts: set[Fact] = set()
        # (subject, predicate) -> objects, (predicate, object) -> subjects
        self._spo: dict[tuple[str, str], set[str]] = {}
        self._pos: dict[tuple[str, str], set[str]] = {}

    def add_fact(
        self,
        subject: str,
        predicate: str,
        object_: str,
        object_type: str = "iri",
        source: str | None = None,
    ) -> None:
        # object_ 인자는 Fact.object 필드로 저장한다(예약어 충돌 회피용 명명).
        self._store(
            Fact(
                subject=subject,
                predicate=predicate,
                object=object_,
                object_type=object_type,
                source=source,
            )
        )

    def add_facts(self, facts: Iterable[Fact]) -> None:
        for fact in facts:
            self._store(fact)

    def _store(self, fact: Fact) -> None:
        # 이미 동일 fact가 있으면 인덱스를 다시 갱신하지 않는다.
        if fact in self._facts:
            return
        self._facts.add(fact)
        self._spo.setdefault((fact.subject, fact.predicate), set()).add(fact.object)
        self._pos.setdefault((fact.predicate, fact.object), set()).add(fact.subject)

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

    def objects(self, subject: str, predicate: str) -> set[str]:
        # 호출자가 내부 인덱스를 변형하지 못하도록 복사본을 반환한다.
        return set(self._spo.get((subject, predicate), set()))

    def subjects(self, predicate: str, object_: str) -> set[str]:
        return set(self._pos.get((predicate, object_), set()))

    def has_fact(self, subject: str, predicate: str, object_: str) -> bool:
        return object_ in self._spo.get((subject, predicate), set())

    def remove_fact(self, subject: str, predicate: str, object_: str) -> None:
        # object_type/source가 달라도 동일 triple(s,p,o)이면 모두 제거한다.
        matching = [
            fact
            for fact in self._facts
            if fact.subject == subject and fact.predicate == predicate and fact.object == object_
        ]
        if not matching:
            return
        for fact in matching:
            self._facts.discard(fact)
        self._discard_from_index(self._spo, (subject, predicate), object_)
        self._discard_from_index(self._pos, (predicate, object_), subject)

    @staticmethod
    def _discard_from_index(
        index: dict[tuple[str, str], set[str]], key: tuple[str, str], value: str
    ) -> None:
        bucket = index.get(key)
        if bucket is None:
            return
        bucket.discard(value)
        if not bucket:
            del index[key]
