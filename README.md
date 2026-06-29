# Python Ontology Toy Project

온톨로지 핵심 개념을 작은 Python 엔진(`ontology_core`)으로 재현하는 교육용 토이 프로젝트입니다.
RDF/OWL 전체가 아니라 아래 개념을 작게 구현합니다.

- Class / subclass, Relation, Instance, Fact(triple)
- domain/range validation, required / enum / compatibility constraint
- inverse / symmetric / transitive / subclass inference
- query / traversal / explain
- CSV·YAML·JSONL storage, optional CLI

지식은 Python class 상속에 박지 않고 `subject, predicate, object` triple 데이터로 표현합니다.

```text
T_A01_REACTOR_A01, type, TemperatureSensor
T_A01_REACTOR_A01, installedOn, Reactor_A01
Reactor_A01, partOf, Unit_A_Reaction
```

## 빠른 시작

개발 도구 설치:

```bash
python3 -m pip install -e ".[dev]"
python3 -c "import ontology_core; print(ontology_core.__version__)"
```

검증(테스트 + 린트):

```bash
bash scripts/verify.sh   # = python3 -m pytest -q && ruff check .
```

CLI:

```bash
python -m ontology_core.cli validate --schema data/factory_schema.yaml --facts data/factory_triples.csv
python -m ontology_core.cli infer --schema data/factory_schema.yaml --facts data/factory_triples.csv --out runs/inferred.csv
python -m ontology_core.cli query-sensor --schema data/factory_schema.yaml --facts data/factory_triples.csv --sensor T_A01_REACTOR_A01
```

예제 스크립트:

```bash
python examples/load_factory.py
python examples/query_sensor_context.py
```

## 문서 색인

- 정본(범위·용어·API·완료기준): [`docs/SSOT.md`](docs/SSOT.md)
- 문서 색인: [`docs/README.md`](docs/README.md)
- 작업 원칙: [`AGENTS.md`](AGENTS.md)
- 엔진 설계: [`docs/design/ontology_engine_design.md`](docs/design/ontology_engine_design.md)
- 샘플 데이터: [`docs/data/factory_sample_data.md`](docs/data/factory_sample_data.md)
- 작업 큐(WBS): [`docs/planning/WBS.md`](docs/planning/WBS.md)
- 문서 운영 규칙: [`docs/GOVERNANCE.md`](docs/GOVERNANCE.md)

패키지 구조와 공개 API는 `docs/SSOT.md` 7·9절을 따릅니다.
