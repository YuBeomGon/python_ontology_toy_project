# Python Ontology Toy Project

이 폴더는 **온톨로지 핵심 개념을 파이썬으로 직접 구현해보는 토이 프로젝트**를 위한 핸드오프 자료입니다.
목표는 RDF/OWL 전체를 구현하는 것이 아니라, 아래 개념을 작게 재현하는 것입니다.

- Class / subclass
- Relation / property
- Instance / individual
- Fact / triple
- Domain / range validation
- Inverse / symmetric / transitive relation inference
- Required property / cardinality / enum validation
- Query / traversal / explain
- CSV/YAML 기반 storage

## 문서 정본

현재 프로젝트 정본 문서는 [`docs/SSOT.md`](docs/SSOT.md)입니다.
문서 색인은 [`docs/README.md`](docs/README.md)를 따릅니다.
작업 원칙은 [`AGENTS.md`](AGENTS.md)를 따릅니다.

## 빠른 시작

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

## 파일 구성

```text
python_ontology_toy_project/
  AGENTS.md
  README.md
  pyproject.toml
  ontology_core/
    __init__.py
  tests/
    conftest.py
    test_scaffold.py
  examples/
    README.md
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
  data/
    factory_schema.yaml
    factory_triples.csv
    bad_triples.csv
  specs/
    codex_task_prompt.md
```

## 추천 작업 순서

1. `docs/SSOT.md`를 읽고 현재 범위와 완료 기준을 확인한다.
2. `docs/concepts/ontology_research.md`를 읽고, 이 프로젝트가 표준 온톨로지와 무엇이 다른지 이해한다.
3. `docs/design/ontology_engine_design.md`를 바탕으로 `ontology_core/` 패키지를 만든다.
4. `data/factory_schema.yaml`과 `data/factory_triples.csv`를 읽는 loader를 구현한다.
5. `bad_triples.csv`를 일부러 함께 로딩해 validation error가 나는지 확인한다.
6. inference를 돌려 `partOf`, `inverseOf`, `subClassOf` closure가 생성되는지 테스트한다.
7. query API를 만들고, `T_A01_REACTOR_A01` 같은 센서의 context를 조회한다.

## 핵심 방향

파이썬 class 상속으로 도메인 객체를 만들 수는 있지만, 이 프로젝트에서는 지식 자체를 코드 구조에 박지 않고 **데이터로 표현**합니다.
즉, 아래 형태를 기본 단위로 둡니다.

```text
subject, predicate, object
T_A01_REACTOR_A01, type, TemperatureSensor
T_A01_REACTOR_A01, installedOn, Reactor_A01
T_A01_REACTOR_A01, observes, Reactor_A01_Temperature
Reactor_A01, partOf, Unit_A_Reaction
Unit_A_Reaction, partOf, Line_A
```

이 구조는 나중에 RDF/Turtle, Neo4j, SQLite, JSONL 등으로 옮기기 쉽습니다.
