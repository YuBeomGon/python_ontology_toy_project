# ADR-0002: v0.1 코어 패키지 범위

## 상태

Accepted

## 배경

이 프로젝트는 온톨로지 개념을 Python으로 작게 구현하는 교육용 엔진입니다.
RDF/OWL/SHACL의 모든 기능을 구현하면 범위가 커져서 학습 목적과 토이 프로젝트 성격을 벗어납니다.

## 결정

v0.1은 `ontology_core` 패키지를 중심으로 다음 기능만 구현합니다.

- dataclass 기반 model
- in-memory triple graph
- schema registry
- YAML schema loader
- CSV fact loader
- validation engine
- reasoning engine
- query helper
- simple explain
- CSV/JSONL export
- optional CLI
- pytest 기반 테스트

다음은 v0.1 비범위로 둡니다.

- 완전한 RDF parser
- 완전한 OWL DL reasoner
- SPARQL 전체 문법
- SQLite adapter
- RDF/Turtle serializer
- Neo4j export
- NetworkX visualization
- LLM tool wrapper

## 결과

구현 순서는 `model/graph -> schema/loader -> validator -> reasoner -> query -> storage/CLI`로 고정합니다.
각 단계는 unit test와 문서 갱신을 포함해야 합니다.

## 대안

RDFLib를 바로 사용할 수 있지만, 이 프로젝트의 목표는 triple graph, validation, inference를 직접 구현하면서 핵심 개념을 이해하는 것입니다.
따라서 v0.1에서는 RDFLib를 필수 의존성으로 두지 않습니다.
