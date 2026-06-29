# Python Ontology Toy Project SSOT

## 1. 목적

이 프로젝트는 RDF/OWL/SHACL 전체를 구현하지 않고, 온톨로지의 핵심 개념을 작은 Python 엔진으로 재현하는 교육용 토이 프로젝트입니다.
지식은 Python 객체 속성에 하드코딩하지 않고 `subject, predicate, object` triple 데이터로 표현합니다.

## 2. 현재 정본

이 문서가 프로젝트 범위, 용어, 아키텍처, 완료 기준의 현재 정본입니다.
상세 설명은 아래 문서로 분리합니다.

- 개념 배경: `docs/concepts/ontology_research.md`
- 엔진 설계: `docs/design/ontology_engine_design.md`
- 샘플 데이터: `docs/data/factory_sample_data.md`
- 작업 분해: `docs/planning/WBS.md`
- 문서 운영: `docs/GOVERNANCE.md`

## 3. v0.1 목표

`ontology_core` 패키지를 구현해 다음 기능을 제공하는 것이 v0.1 목표입니다.

- CSV/YAML load
- in-memory triple graph
- pattern matching query
- schema registry
- superclass closure
- domain/range validation
- required relation validation
- enum validation
- sensor-variable compatibility validation
- subclass type inference
- inverse relation materialization
- transitive relation closure
- symmetric relation materialization
- query helper
- simple explain
- CSV/JSONL export
- optional CLI
- pytest 기반 unit/smoke test

## 4. v0.1 비범위

다음 항목은 v0.1에서 구현하지 않습니다.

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

## 5. 핵심 용어

| 용어 | 의미 |
| --- | --- |
| Class | 도메인 개념 또는 범주입니다. 예: `Sensor`, `Equipment` |
| Relation | subject와 object를 연결하는 의미 있는 관계입니다. 예: `installedOn`, `partOf` |
| Instance | class에 속하는 실제 개체입니다. 예: `T_A01_REACTOR_A01` |
| Fact | 하나의 triple입니다. 예: `T_A01_REACTOR_A01 installedOn Reactor_A01` |
| Constraint | graph가 만족해야 하는 규칙입니다. 예: `Sensor requires installedOn` |
| Inference | 기존 fact와 schema에서 새 fact를 materialize하는 과정입니다. |

## 6. 데이터 기준

샘플 데이터는 `data/` 아래에 둡니다.

- `data/factory_schema.yaml`: class, relation, constraints 정의
- `data/factory_triples.csv`: 정상 factory graph fact
- `data/bad_triples.csv`: validator 테스트용 오류 fact
- `data/data_summary.json`: 데이터 행 수 요약

현재 기준 데이터는 다음 규모입니다.

- `factory_schema.yaml`: 29개 class, 22개 relation
- `factory_triples.csv`: header 제외 1,242개 fact
- `bad_triples.csv`: header 제외 20개 fact

## 7. 구현 구조

v0.1의 목표 패키지 구조는 다음과 같습니다.

```text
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
```

각 모듈의 책임은 `docs/design/ontology_engine_design.md`를 따릅니다.

## 8. 개발 명령

개발 도구를 설치합니다.

```bash
python3 -m pip install -e ".[dev]"
```

패키지 import를 확인합니다.

```bash
python3 -c "import ontology_core; print(ontology_core.__version__)"
```

테스트를 실행합니다.

```bash
python3 -m pytest
```

린트를 실행합니다.

```bash
ruff check .
```

## 9. API 기준

v0.1 공개 API는 다음과 같습니다. query/explain/storage helper는 `graph`를 첫 인자로 받습니다.
상세 설명은 `docs/design/ontology_engine_design.md`를 따릅니다.

### DTO (`ontology_core.model`)

- `ClassDef`, `RelationDef`, `Fact`, `ValidationIssue` (frozen dataclass)

### Graph (`ontology_core.graph`)

- `OntologyGraph.add_fact`, `.add_facts`, `.query`, `.objects`, `.subjects`, `.has_fact`, `.remove_fact`

### Schema (`ontology_core.schema`)

- `SchemaRegistry.is_subclass_of`, `.get_all_superclasses`

### Loader (`ontology_core.loader`)

- `load_schema(path) -> SchemaRegistry`
- `load_facts(path) -> OntologyGraph`

### Validator / Reasoner

- `validate(graph, schema) -> list[ValidationIssue]`
- `infer(graph, schema) -> list[Fact]`

### Query (`ontology_core.query`)

- `get_types(graph, entity_id) -> set[str]`
- `get_all_parents(graph, entity_id, relation="partOf") -> set[str]`
- `get_all_children(graph, entity_id, relation="partOf") -> set[str]`
- `get_sensor_context(graph, sensor_id) -> dict[str, set[str]]` (types/equipment/variable/unit/parents)
- `get_equipment_sensors(graph, equipment_id) -> set[str]`

### Explain (`ontology_core.explain`)

- `explain_path(graph, start, target, relation="partOf") -> list[str]`

### Storage (`ontology_core.storage`)

- `export_csv(graph, path)`, `export_jsonl(graph, path)`, `import_csv(path) -> OntologyGraph`

### CLI (`ontology_core.cli`)

- `python -m ontology_core.cli {validate,infer,query-sensor}` (사용법은 design 10장)

## 10. 완료 기준

v0.1은 다음 기준을 만족해야 완료로 봅니다.

- `ontology_core` 패키지를 import할 수 있습니다.
- `data/factory_schema.yaml`을 로딩할 수 있습니다.
- `data/factory_triples.csv`의 1,242개 fact를 로딩할 수 있습니다.
- `data/bad_triples.csv`의 20개 fact를 로딩할 수 있습니다.
- 정상 데이터 validation error가 0입니다.
- bad 데이터에서 의도된 오류 5종을 검출합니다.
- subclass, inverse, transitive, symmetric inference가 동작합니다.
- `T_A01_REACTOR_A01` 센서 context를 조회할 수 있습니다.
- `Reactor_A01` 설비 센서를 조회할 수 있습니다.
- CSV/JSONL export가 동작합니다.
- CLI 구현 여부와 사용법이 문서에 명시됩니다.
- pytest smoke test가 전체 pipeline을 검증합니다.
- README, docs, AGENTS.md가 실제 코드와 충돌하지 않습니다.

## 11. 변경 원칙

코드 동작이 바뀌면 관련 문서도 같은 작업 단위에서 갱신합니다.
정본 내용이 바뀌면 `docs/SSOT.md`를 먼저 갱신하고, 상세 문서는 링크 또는 세부 설명만 유지합니다.
