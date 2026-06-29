# Python Ontology Toy Project WBS

## 0. 문서 목적

이 문서는 `python_ontology_toy_project`의 전체 작업을 스캐폴딩부터 v0.1 완료까지 분해한 WBS입니다.
현재 저장소는 문서와 샘플 데이터만 있는 상태이므로, 첫 단계는 문서 거버넌스와 프로젝트 구조를 고정하는 것입니다.

이 WBS는 다음 자료를 기준으로 합니다.

- `README.md`
- 사용자 제공 `AGENTS.md` 작업 원칙
- `docs/SSOT.md`
- `docs/concepts/ontology_research.md`
- `docs/design/ontology_engine_design.md`
- `docs/data/factory_sample_data.md`
- `specs/codex_task_prompt.md`
- `data/factory_schema.yaml`
- `data/factory_triples.csv`
- `data/bad_triples.csv`

## 1. 범위

### 1.1 v0.1 포함 범위

- 문서 하이어라키와 거버넌스 정리
- Python 패키지 스캐폴딩
- `ontology_core` 코어 패키지 구현
- YAML schema loader와 CSV fact loader
- in-memory triple graph
- schema registry와 superclass closure
- validation engine
- reasoning engine
- query helper와 explain helper
- CSV/JSONL storage export
- optional CLI
- examples
- pytest 기반 unit/smoke test
- README, docs, AGENTS.md 동기화

### 1.2 v0.1 비범위

- 완전한 RDF parser
- 완전한 OWL DL reasoner
- SPARQL 전체 문법
- blank node
- IRI normalization 전체
- datatype reasoning 전체
- 분산 graph store
- 동시성 제어
- 대용량 index optimization
- SQLite adapter
- RDF/Turtle serializer
- Neo4j export
- NetworkX visualization
- LLM tool wrapper

## 2. 산출물 구조

```text
python_ontology_toy_project/
  AGENTS.md
  README.md
  pyproject.toml
  ontology_core/
    __init__.py
    model.py
    graph.py
    schema.py
    loader.py
    validator.py
    reasoner.py
    query.py
    explain.py
    storage.py
    cli.py
  tests/
    conftest.py
    test_model.py
    test_graph.py
    test_schema.py
    test_loader.py
    test_validator.py
    test_reasoner.py
    test_query.py
    test_storage.py
    test_cli.py
    test_smoke.py
  examples/
    load_factory.py
    query_sensor_context.py
  docs/
    README.md
    SSOT.md
    GOVERNANCE.md
    concepts/
      ontology_research.md
    design/
      ontology_engine_design.md
    data/
      factory_sample_data.md
    decisions/
      ADR-0001-doc-governance.md
      ADR-0002-core-package-scope.md
    planning/
      WBS.md
```

## 3. 상태 정의

| 상태 | 의미 |
| --- | --- |
| Planned | 아직 시작하지 않은 작업 |
| In Progress | 현재 진행 중인 작업 |
| Blocked | 외부 결정이나 선행 작업 때문에 진행할 수 없는 작업 |
| Done | 산출물, 테스트, 문서 완료 기준을 만족한 작업 |

## 4. 전체 마일스톤

| 마일스톤 | 목표 | 완료 기준 |
| --- | --- | --- |
| M0 | 문서 거버넌스 확정 | `AGENTS.md`, `docs/SSOT.md`, `docs/GOVERNANCE.md`, ADR 작성 |
| M1 | 프로젝트 스캐폴딩 | 패키지 import와 pytest 실행 가능 |
| M2 | Core graph engine | model, graph, schema, loader 테스트 통과 |
| M3 | Validation engine | 정상 데이터 error 0, bad 데이터 의도 오류 검출 |
| M4 | Reasoning engine | subclass, inverse, transitive, symmetric inference 검증 |
| M5 | Query/storage/CLI | sensor context, export, CLI smoke 검증 |
| M6 | v0.1 release readiness | 전체 테스트, lint, 문서 동기화 완료 |

## 5. WBS

### WBS-0. 문서 거버넌스 정비

| ID | 작업 | 산출물 | 의존성 | 완료 기준 | 상태 |
| --- | --- | --- | --- | --- | --- |
| WBS-0.1 | 문서 하이어라키 확정 | `docs/README.md`, `docs/SSOT.md`, `docs/GOVERNANCE.md` | 없음 | README는 색인만 담당하고, 정본 정의는 `docs/SSOT.md`에 모인다. | Done |
| WBS-0.2 | 기존 문서 역할 재정의 | `docs/concepts/ontology_research.md`, `docs/design/ontology_engine_design.md`, `docs/data/factory_sample_data.md` | WBS-0.1 | 기존 `01/02/03` 문서의 역할이 concepts/design/data로 분리된다. | Done |
| WBS-0.3 | 문서 운영 원칙 작성 | `docs/GOVERNANCE.md` | WBS-0.1 | SSOT, 링크 우선, 중복 제거, 코드 변경 시 문서 갱신 규칙이 명시된다. | Done |
| WBS-0.4 | ADR 체계 도입 | `docs/decisions/ADR-0001-doc-governance.md` | WBS-0.3 | 문서 거버넌스 결정과 이유가 기록된다. | Done |
| WBS-0.5 | v0.1 범위 ADR 작성 | `docs/decisions/ADR-0002-core-package-scope.md` | WBS-0.3 | v0.1 포함/비포함 범위가 결정 기록으로 남는다. | Done |
| WBS-0.6 | 작업 원칙 문서 작성 | `AGENTS.md` | WBS-0.3 | 가독성 우선, 하드코딩 금지, IO 계약 고정, 문서 동기화, 테스트 원칙, Python 모듈 헤더 규칙이 작업자 기준으로 명시된다. | Done |

### WBS-1. 프로젝트 스캐폴딩

| ID | 작업 | 산출물 | 의존성 | 완료 기준 | 상태 |
| --- | --- | --- | --- | --- | --- |
| WBS-1.1 | Python 프로젝트 설정 작성 | `pyproject.toml` | WBS-0.5 | pytest와 ruff 설정이 프로젝트 파일에 정의된다. | Done |
| WBS-1.2 | 패키지 디렉터리 생성 | `ontology_core/__init__.py` | WBS-1.1 | `python -c "import ontology_core"`가 성공한다. | Done |
| WBS-1.3 | 테스트 디렉터리 생성 | `tests/conftest.py` | WBS-1.1 | `python -m pytest`가 테스트 수집을 수행한다. | Done |
| WBS-1.4 | 예제 디렉터리 생성 | `examples/` | WBS-1.2 | 예제 스크립트가 들어갈 위치가 고정된다. | Done |
| WBS-1.5 | 개발 명령 문서화 | `README.md`, `docs/SSOT.md` | WBS-1.1 | 설치, 테스트, CLI 실행 명령이 문서에 있다. | Done |

### WBS-2. 코어 데이터 모델

| ID | 작업 | 산출물 | 의존성 | 완료 기준 | 상태 |
| --- | --- | --- | --- | --- | --- |
| WBS-2.1 | ontology DTO 정의 | `ontology_core/model.py` | WBS-1.2 | `ClassDef`, `RelationDef`, `Fact`, `ValidationIssue`가 frozen dataclass로 정의된다. | Done |
| WBS-2.2 | constraint DTO 정의 | `ontology_core/model.py` | WBS-2.1 | required relation, enum value, compatibility rule을 표현할 수 있다. | Done |
| WBS-2.3 | built-in predicate 정책 정의 | `ontology_core/model.py` 또는 `ontology_core/schema.py` | WBS-2.1 | `type`, `subClassOf` 처리 정책이 validator와 reasoner에서 공유된다. | Done |
| WBS-2.4 | model unit test 작성 | `tests/test_model.py` | WBS-2.1 | dataclass equality, immutability, 기본값 테스트가 통과한다. | Done |

### WBS-3. In-memory Graph Store

| ID | 작업 | 산출물 | 의존성 | 완료 기준 | 상태 |
| --- | --- | --- | --- | --- | --- |
| WBS-3.1 | `OntologyGraph` 기본 구현 | `ontology_core/graph.py` | WBS-2.1 | `add_fact`, `add_facts`, `query`가 동작한다. | Done |
| WBS-3.2 | graph index 구현 | `ontology_core/graph.py` | WBS-3.1 | `objects`, `subjects`, `has_fact`가 index 기반으로 동작한다. | Done |
| WBS-3.3 | fact 제거 구현 | `ontology_core/graph.py` | WBS-3.2 | `remove_fact`가 fact set과 index를 함께 갱신한다. | Done |
| WBS-3.4 | graph unit test 작성 | `tests/test_graph.py` | WBS-3.1 | add/query/remove/duplicate handling 테스트가 통과한다. | Done |

### WBS-4. Schema Registry

| ID | 작업 | 산출물 | 의존성 | 완료 기준 | 상태 |
| --- | --- | --- | --- | --- | --- |
| WBS-4.1 | class registry 구현 | `ontology_core/schema.py` | WBS-2.1 | class 추가와 lookup이 가능하다. | Done |
| WBS-4.2 | relation registry 구현 | `ontology_core/schema.py` | WBS-2.1 | relation 추가와 lookup이 가능하다. | Done |
| WBS-4.3 | superclass closure 구현 | `ontology_core/schema.py` | WBS-4.1 | `TemperatureSensor -> Sensor -> Asset -> Thing` 관계를 확인할 수 있다. | Done |
| WBS-4.4 | subclass check 구현 | `ontology_core/schema.py` | WBS-4.3 | `is_subclass_of(child, parent)`가 자기 자신과 상위 class를 처리한다. | Done |
| WBS-4.5 | constraint registry 구현 | `ontology_core/schema.py` | WBS-2.2 | required/enum/compatibility constraints를 조회할 수 있다. | Done |
| WBS-4.6 | schema unit test 작성 | `tests/test_schema.py` | WBS-4.1 | hierarchy, relation, constraint lookup 테스트가 통과한다. | Done |

### WBS-5. Loader

| ID | 작업 | 산출물 | 의존성 | 완료 기준 | 상태 |
| --- | --- | --- | --- | --- | --- |
| WBS-5.1 | YAML schema loader 구현 | `ontology_core/loader.py` | WBS-4.5 | `data/factory_schema.yaml`에서 29개 class, 22개 relation, constraints를 로딩한다. | Done |
| WBS-5.2 | CSV fact loader 구현 | `ontology_core/loader.py` | WBS-3.1 | `data/factory_triples.csv`에서 1,242개 fact를 로딩한다. | Done |
| WBS-5.3 | CSV header와 object 예약어 처리 | `ontology_core/loader.py` | WBS-5.2 | CSV의 `object` 컬럼을 코드 내부 `object_`로 안전하게 변환한다. | Done |
| WBS-5.4 | bad triples loader 테스트 | `tests/test_loader.py` | WBS-5.2 | `data/bad_triples.csv` 20개 fact를 로딩할 수 있다. | Done |

### WBS-6. Validator

| ID | 작업 | 산출물 | 의존성 | 완료 기준 | 상태 |
| --- | --- | --- | --- | --- | --- |
| WBS-6.1 | validator entrypoint 구현 | `ontology_core/validator.py` | WBS-5.1, WBS-5.2 | `validate(graph, schema)`가 `list[ValidationIssue]`를 반환한다. | Done |
| WBS-6.2 | unknown relation validation | `ontology_core/validator.py` | WBS-6.1 | `installedAt` 같은 미등록 relation을 검출한다. | Done |
| WBS-6.3 | unknown class validation | `ontology_core/validator.py` | WBS-6.1 | `type` fact의 object가 미등록 class일 때 issue를 반환한다. | Done |
| WBS-6.4 | domain validation | `ontology_core/validator.py` | WBS-4.4, WBS-6.1 | subject type이 relation domain과 호환되는지 검증한다. | Done |
| WBS-6.5 | range validation | `ontology_core/validator.py` | WBS-4.4, WBS-6.1 | iri object type이 relation range와 호환되는지 검증한다. | Done |
| WBS-6.6 | required relation validation | `ontology_core/validator.py` | WBS-4.5, WBS-6.1 | `S_ORPHAN`의 `installedOn` 누락을 검출한다. | Done |
| WBS-6.7 | enum validation | `ontology_core/validator.py` | WBS-4.5, WBS-6.1 | sensor unit과 alarm severity allowed values를 검증한다. | Done |
| WBS-6.8 | compatibility validation | `ontology_core/validator.py` | WBS-4.5, WBS-6.1 | `TemperatureSensor observes PressureVariable`을 검출한다. | Done |
| WBS-6.8.1 | unknown instance validation | `ontology_core/validator.py` | WBS-6.1 | 정의되지 않은 iri object 참조(design 6.1)를 검출한다. bad 데이터 5번째 오류 코드. | Done |
| WBS-6.9 | validator unit test 작성 | `tests/test_validator.py` | WBS-6.2 | bad triples의 의도 오류 5종을 코드별로 검증한다. | Done |

### WBS-7. Reasoner

| ID | 작업 | 산출물 | 의존성 | 완료 기준 | 상태 |
| --- | --- | --- | --- | --- | --- |
| WBS-7.1 | reasoner entrypoint 구현 | `ontology_core/reasoner.py` | WBS-5.1, WBS-5.2 | `infer(graph, schema)`가 inferred facts를 반환한다. | Done |
| WBS-7.2 | subclass type inference | `ontology_core/reasoner.py` | WBS-4.4, WBS-7.1 | `T_A01_REACTOR_A01 type Sensor/Asset/Thing`을 추론한다. | Done |
| WBS-7.3 | inverse relation materialization | `ontology_core/reasoner.py` | WBS-7.1 | `installedOn`에서 `hasSensor` fact를 생성한다. | Done |
| WBS-7.4 | transitive closure 구현 | `ontology_core/reasoner.py` | WBS-7.1 | `Reactor_A01 partOf Factory_01`을 추론한다. | Done |
| WBS-7.5 | symmetric relation materialization | `ontology_core/reasoner.py` | WBS-7.1 | `connectedTo` 역방향 fact를 생성한다. | Done |
| WBS-7.6 | inference source 정책 적용 | `ontology_core/reasoner.py` | WBS-7.2 | 추론 fact의 source가 `inferred:<rule>` 형식이다. | Done |
| WBS-7.7 | reasoner unit test 작성 | `tests/test_reasoner.py` | WBS-7.2 | subclass, inverse, transitive, symmetric 테스트가 통과한다. | Done |

### WBS-8. Query와 Explain

| ID | 작업 | 산출물 | 의존성 | 완료 기준 | 상태 |
| --- | --- | --- | --- | --- | --- |
| WBS-8.1 | type query helper 구현 | `ontology_core/query.py` | WBS-3.2 | `get_types(entity_id)`가 type set을 반환한다. | Done |
| WBS-8.2 | parent traversal 구현 | `ontology_core/query.py` | WBS-3.2 | `get_all_parents(entity_id, relation="partOf")`가 상위 경로를 반환한다. | Done |
| WBS-8.3 | child traversal 구현 | `ontology_core/query.py` | WBS-3.2 | `get_all_children(entity_id, relation="partOf")`가 하위 노드를 반환한다. | Done |
| WBS-8.4 | sensor context helper 구현 | `ontology_core/query.py` | WBS-8.1, WBS-8.2 | `T_A01_REACTOR_A01`의 sensor type, equipment, variable, unit, parents를 반환한다. | Done |
| WBS-8.5 | equipment sensors helper 구현 | `ontology_core/query.py` | WBS-7.3 | `Reactor_A01`의 온도/압력/유량/진동 센서를 반환한다. | Done |
| WBS-8.6 | explain path 구현 | `ontology_core/explain.py` | WBS-8.2 | sensor 또는 equipment에서 factory까지 readable path를 반환한다. | Done |
| WBS-8.7 | query unit test 작성 | `tests/test_query.py` | WBS-8.4 | 문서의 추천 query 예시와 결과가 일치한다. | Done |

### WBS-9. Storage

| ID | 작업 | 산출물 | 의존성 | 완료 기준 | 상태 |
| --- | --- | --- | --- | --- | --- |
| WBS-9.1 | CSV export 구현 | `ontology_core/storage.py` | WBS-3.1 | graph facts를 `subject,predicate,object,object_type,source` 형식으로 저장한다. | Done |
| WBS-9.2 | CSV import wrapper 구현 | `ontology_core/storage.py` | WBS-5.2 | storage API에서 CSV fact import를 호출할 수 있다. | Done |
| WBS-9.3 | JSONL export 구현 | `ontology_core/storage.py` | WBS-3.1 | fact 단위 JSONL 파일을 저장한다. | Done |
| WBS-9.4 | storage unit test 작성 | `tests/test_storage.py` | WBS-9.1 | export 후 reload한 fact 수와 핵심 fact가 일치한다. | Done |

### WBS-10. CLI와 Examples

| ID | 작업 | 산출물 | 의존성 | 완료 기준 | 상태 |
| --- | --- | --- | --- | --- | --- |
| WBS-10.1 | CLI 기본 구조 구현 | `ontology_core/cli.py` | WBS-5.1, WBS-5.2 | `python -m ontology_core.cli --help`가 동작한다. | Done |
| WBS-10.2 | `validate` command 구현 | `ontology_core/cli.py` | WBS-6.9 | 정상 데이터 error 0, bad 데이터 issue 출력이 가능하다. | Done |
| WBS-10.3 | `infer` command 구현 | `ontology_core/cli.py` | WBS-7.7, WBS-9.1 | inferred triples CSV를 생성한다. | Done |
| WBS-10.4 | `query-sensor` command 구현 | `ontology_core/cli.py` | WBS-8.4 | `T_A01_REACTOR_A01` context를 출력한다. | Done |
| WBS-10.5 | factory load example 작성 | `examples/load_factory.py` | WBS-5.1, WBS-5.2 | schema와 facts를 로딩하는 예제가 실행된다. | Done |
| WBS-10.6 | sensor query example 작성 | `examples/query_sensor_context.py` | WBS-8.4 | 센서 context 조회 예제가 실행된다. | Done |
| WBS-10.7 | CLI test 작성 | `tests/test_cli.py` | WBS-10.2 | validate, infer, query-sensor smoke 테스트가 통과한다. | Done |

### WBS-11. 통합 테스트와 품질 게이트

| ID | 작업 | 산출물 | 의존성 | 완료 기준 | 상태 |
| --- | --- | --- | --- | --- | --- |
| WBS-11.1 | smoke pipeline test 작성 | `tests/test_smoke.py` | WBS-10.4 | schema load -> facts load -> validate -> infer -> query 흐름이 통과한다. | Done |
| WBS-11.2 | 정상 데이터 검증 기준 고정 | `tests/test_validator.py` | WBS-6.9 | `factory_triples.csv` validation error가 0이다. | Done |
| WBS-11.3 | bad 데이터 검증 기준 고정 | `tests/test_validator.py` | WBS-6.9 | bad triples의 의도 오류 5종이 검출된다. | Done |
| WBS-11.4 | 전체 pytest 실행 | 테스트 실행 결과 | WBS-11.1 | `python -m pytest`가 통과한다. | Done |
| WBS-11.5 | lint 실행 | lint 실행 결과 | WBS-1.1 | `ruff check .`가 통과한다. | Done |
| WBS-11.6 | CLI smoke 실행 | 실행 로그 | WBS-10.7 | validate, infer, query-sensor 명령이 문서 예시대로 동작한다. | Done |

### WBS-12. 문서 동기화와 종료

| ID | 작업 | 산출물 | 의존성 | 완료 기준 | 상태 |
| --- | --- | --- | --- | --- | --- |
| WBS-12.1 | `docs/SSOT.md` 구현 내용 반영 | `docs/SSOT.md` | WBS-11.4 | 실제 코드 시그니처, 실행 흐름, 완료 기준이 정본 문서와 일치한다. | Done |
| WBS-12.2 | README 갱신 | `README.md` | WBS-12.1 | README는 프로젝트 소개, 빠른 시작, 문서 색인만 포함한다. | Done |
| WBS-12.3 | design 문서 갱신 | `docs/design/ontology_engine_design.md` | WBS-12.1 | 구현 결과와 충돌하는 설계 설명이 없다. | Done |
| WBS-12.4 | data 문서 갱신 | `docs/data/factory_sample_data.md` | WBS-12.1 | schema/triples/bad triples 설명이 실제 데이터와 일치한다. | Done |
| WBS-12.5 | planning 문서 상태 갱신 | `docs/planning/WBS.md` | WBS-11.6 | 완료된 작업의 상태가 Done으로 갱신된다. | Done |
| WBS-12.6 | 작업 원칙 문서 동기화 | `AGENTS.md` | WBS-12.1 | `AGENTS.md`가 `README.md` 색인과 `docs/SSOT.md` 정본 정책을 따르며, 실제 테스트/문서 완료 기준과 충돌하지 않는다. | Done |
| WBS-12.7 | v0.1 완료 판정 | release checklist | WBS-12.6 | 스펙 요구사항 1-8 충족과 optional CLI 구현 여부가 명시된다. | Done |

## 6. 주요 의존성 흐름

```text
WBS-0 문서 거버넌스
  -> WBS-1 프로젝트 스캐폴딩
  -> WBS-2 데이터 모델
  -> WBS-3 Graph Store
  -> WBS-4 Schema Registry
  -> WBS-5 Loader
  -> WBS-6 Validator
  -> WBS-7 Reasoner
  -> WBS-8 Query / Explain
  -> WBS-9 Storage
  -> WBS-10 CLI / Examples
  -> WBS-11 통합 테스트와 품질 게이트
  -> WBS-12 문서 동기화와 종료
```

## 7. v0.1 완료 체크리스트

- [x] `ontology_core` 패키지를 import할 수 있다.
- [x] `data/factory_schema.yaml`을 로딩할 수 있다.
- [x] `data/factory_triples.csv` 1,242개 fact를 로딩할 수 있다.
- [x] `data/bad_triples.csv` 20개 fact를 로딩할 수 있다.
- [x] 정상 데이터 validation error가 0이다.
- [x] bad 데이터에서 의도 오류 5종을 검출한다.
- [x] subclass type inference가 동작한다.
- [x] inverse relation materialization이 동작한다.
- [x] transitive relation closure가 동작한다.
- [x] symmetric relation materialization이 동작한다.
- [x] `get_sensor_context(graph, "T_A01_REACTOR_A01")`가 문서 예시 수준의 context를 반환한다.
- [x] `get_equipment_sensors(graph, "Reactor_A01")`가 설비 센서를 반환한다.
- [x] CSV export 후 reload가 가능하다.
- [x] JSONL export가 가능하다.
- [x] CLI `validate`, `infer`, `query-sensor`가 동작한다.
- [x] examples가 실행된다.
- [x] `python -m pytest`가 통과한다.
- [x] `ruff check .`가 통과한다.
- [x] README와 docs가 실제 코드와 일치한다.
- [x] `AGENTS.md`가 작업 원칙, 문서 정본, 테스트 완료 기준과 일치한다.
- [x] v0.1 비범위가 문서에 명시되어 있다.

## 7.1 v0.1 릴리스 판정 (WBS-12.7)

`specs/codex_task_prompt.md` 요구사항 1-9 충족 현황(최종 검증: `bash scripts/verify.sh` → 100 passed, ruff OK):

| # | 요구사항 | 충족 근거 |
| --- | --- | --- |
| 1 | DTO (`ClassDef`/`RelationDef`/`Fact`/`ValidationIssue`) | `ontology_core/model.py`, `tests/test_model.py` |
| 2 | `OntologyGraph` (add_fact/query/objects/subjects/has_fact) | `graph.py`, `tests/test_graph.py` |
| 3 | `SchemaRegistry` (lookup/superclass closure/subclass check) | `schema.py`, `tests/test_schema.py` |
| 4 | YAML schema loader / CSV fact loader | `loader.py`, `tests/test_loader.py` |
| 5 | Validator (unknown relation/class, domain/range, required, enum, compatibility) | `validator.py`, `tests/test_validator.py` |
| 6 | Reasoner (subclass/inverse/transitive/symmetric) | `reasoner.py`, `tests/test_reasoner.py` |
| 7 | Query helpers (sensor_context/equipment_sensors/all_parents/all_children) | `query.py`, `tests/test_query.py` |
| 8 | Pytest (normal + bad 데이터) | `tests/test_acceptance.py`, `tests/test_smoke.py` 등 100 tests |
| 9 | optional CLI (`validate`/`infer`/`query-sensor`) | **구현됨** — `cli.py`, `tests/test_cli.py` |

판정: 요구사항 1-8 전부 충족, optional CLI(9) 구현 완료. **v0.1 DONE.**

## 8. 후속 백로그

아래 항목은 v0.1 완료 이후 별도 WBS로 분리한다.

- RDF/Turtle export
- SQLite storage adapter
- Neo4j Cypher export
- NetworkX visualization
- LLM tool wrapper
- fault event time-series window 연결
- alarm threshold와 sensor observation 연결
- maintenance action recommendation
