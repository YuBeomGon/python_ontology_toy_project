# 파이썬 온톨로지 토이 엔진 설계

## 0. 설계 목표

이 프로젝트의 목표는 “온톨로지처럼 동작하는 작은 파이썬 엔진”을 만드는 것입니다.

구현 목표:

```text
1. schema와 facts를 분리한다.
2. class/relation/instance/fact를 모두 데이터로 다룬다.
3. domain/range/required/cardinality/enum validation을 한다.
4. subclass/inverse/transitive/symmetric inference를 한다.
5. 간단한 pattern query와 graph traversal을 지원한다.
6. CSV/YAML storage를 지원한다.
7. 나중에 RDF/OWL/Neo4j export가 가능하도록 triple 중심으로 설계한다.
```

비목표:

```text
완전한 OWL 구현
완전한 SPARQL 구현
대용량 graph DB 구현
RDF serializer 전체 구현
```

## 1. 추천 패키지 구조

```text
ontology_core/
  __init__.py
  model.py          # dataclass: ClassDef, RelationDef, Fact, Constraint, ValidationIssue
  graph.py          # OntologyGraph: add_fact(s)/query/objects/subjects/has_fact/remove_fact
  schema.py         # Schema registry and lookup
  loader.py         # CSV/YAML loader
  validator.py      # validation engine
  reasoner.py       # inference engine
  query.py          # high-level query helpers
  storage.py        # CSV/JSONL export/import
  explain.py        # proof/explanation support
  cli.py            # optional command-line interface

tests/
  test_loader.py
  test_validator.py
  test_reasoner.py
  test_query.py

examples/
  load_factory.py
  query_sensor_context.py
```

## 2. 핵심 데이터 모델

### 2.1 ClassDef

```python
from dataclasses import dataclass, field
from typing import Optional

@dataclass(frozen=True)
class ClassDef:
    id: str
    label: str | None = None
    parent_ids: frozenset[str] = frozenset()
    description: str | None = None
```

역할:

```text
Sensor
TemperatureSensor subClassOf Sensor
Equipment
Pump subClassOf Equipment
```

### 2.2 RelationDef

```python
@dataclass(frozen=True)
class RelationDef:
    id: str
    domain: str | None = None
    range: str | None = None
    inverse_of: str | None = None
    transitive: bool = False
    symmetric: bool = False
    functional: bool = False
    description: str | None = None
```

역할:

```text
installedOn domain Sensor range Equipment inverseOf hasSensor
partOf domain Asset range Asset transitive true
connectedTo domain Equipment range Equipment symmetric true
observes domain Sensor range ProcessVariable
```

### 2.3 Fact

```python
@dataclass(frozen=True)
class Fact:
    subject: str
    predicate: str
    object: str
    object_type: str = "iri"  # iri | literal
    source: str | None = None
```

역할:

```text
T101 type TemperatureSensor
T101 installedOn Reactor_01
T101 observes Reactor_01_Temperature
Reactor_01 partOf Line_A
T101 hasUnit Celsius
```

### 2.4 Constraint

처음에는 복잡한 class 계층보다 단순 dict 기반이 좋습니다.

```python
@dataclass(frozen=True)
class RequiredRelationConstraint:
    target_class: str
    predicate: str
    min_count: int = 1
    max_count: int | None = None
```

```python
@dataclass(frozen=True)
class AllowedObjectClassConstraint:
    subject_class: str
    predicate: str
    object_class: str
```

```python
@dataclass(frozen=True)
class EnumValueConstraint:
    target_class: str
    predicate: str
    allowed_values: frozenset[str]
```

## 3. OntologyGraph API

최소 API는 다음 정도면 충분합니다.

```python
class OntologyGraph:
    def add_fact(self, subject: str, predicate: str, object_: str, object_type: str = "iri", source: str | None = None) -> None:
        ...

    def remove_fact(self, subject: str, predicate: str, object_: str) -> None:
        ...

    def query(self, subject: str | None = None, predicate: str | None = None, object_: str | None = None) -> list[Fact]:
        ...

    def objects(self, subject: str, predicate: str) -> set[str]:
        ...

    def subjects(self, predicate: str, object_: str) -> set[str]:
        ...

    def has_fact(self, subject: str, predicate: str, object_: str) -> bool:
        ...
```

내부 index는 3개 정도 두면 좋습니다.

```python
spo: dict[tuple[str, str], set[str]]
pos: dict[tuple[str, str], set[str]]
all_facts: set[Fact]
```

PoC에서는 set만 써도 됩니다.

## 4. SchemaRegistry API

```python
class SchemaRegistry:
    def add_class(self, class_def: ClassDef) -> None:
        ...

    def add_relation(self, relation_def: RelationDef) -> None:
        ...

    def is_subclass_of(self, child: str, parent: str) -> bool:
        ...

    def get_relation(self, relation_id: str) -> RelationDef | None:
        ...

    def get_all_superclasses(self, class_id: str) -> set[str]:
        ...
```

`is_subclass_of`는 validation과 reasoning 양쪽에서 계속 쓰입니다.

## 5. Loader 설계

### 5.1 YAML schema loader

입력:

```yaml
classes:
  TemperatureSensor:
    parent: Sensor

relations:
  installedOn:
    domain: Sensor
    range: Equipment
    inverse_of: hasSensor
```

출력:

```python
SchemaRegistry
```

### 5.2 CSV fact loader

입력:

```csv
subject,predicate,object,object_type,source
T101,type,TemperatureSensor,iri,manual
T101,installedOn,Reactor_01,iri,manual
```

출력:

```python
OntologyGraph
```

주의:

```text
object 컬럼은 Python 예약어 object와 충돌하므로 코드 내부에서는 object_ 사용
CSV 헤더는 object 그대로 사용해도 무방
```

## 6. Validation 설계

검증은 처음부터 복잡하게 가지 말고 아래 순서로 구현합니다.

### 6.1 Unknown symbol validation

```text
존재하지 않는 class를 type으로 쓰는가?
존재하지 않는 relation을 predicate로 쓰는가?
존재하지 않는 instance를 object로 참조하는가?
```

단, `type`, `subClassOf`, `domain`, `range` 같은 built-in predicate는 별도로 허용합니다.

### 6.2 Domain/range validation

예:

```text
installedOn domain Sensor range Equipment
T101 installedOn Reactor_01
T101 type TemperatureSensor
TemperatureSensor subClassOf Sensor
Reactor_01 type Reactor
Reactor subClassOf Equipment
=> valid
```

불량 예:

```text
TemperatureSensor_999 installedOn TemperatureVariable_999
=> object가 Equipment가 아니므로 invalid
```

### 6.3 Required relation validation

예:

```text
Sensor requires installedOn min_count 1
Sensor requires observes min_count 1
```

불량 예:

```text
S_ORPHAN type TemperatureSensor
S_ORPHAN observes ReactorTemperature
S_ORPHAN hasUnit Celsius
# installedOn 없음
```

### 6.4 Sensor-variable compatibility validation

처음부터 OWL restriction으로 일반화하려 하지 말고 rule table로 처리합니다.

```yaml
compatibility_rules:
  - subject_class: TemperatureSensor
    predicate: observes
    object_class: TemperatureVariable
  - subject_class: PressureSensor
    predicate: observes
    object_class: PressureVariable
```

### 6.5 ValidationIssue

```python
@dataclass(frozen=True)
class ValidationIssue:
    severity: str        # error | warning
    code: str            # DOMAIN_MISMATCH, RANGE_MISMATCH, REQUIRED_MISSING, UNKNOWN_RELATION
    message: str
    subject: str | None = None
    predicate: str | None = None
    object: str | None = None
```

severity 정책: domain mismatch, required missing, enum 위반, compatibility 위반, unknown
relation/class/instance는 `error`로 둡니다. range mismatch는 정상 데이터도 인접 class를
object로 쓰는 경우가 있어(`mitigatedBy` → `Procedure`) `warning`으로 둡니다.
SSOT 완료기준이 "정상 데이터 error 0"이므로, soft 위반은 warning으로 보고합니다.

## 7. Reasoner 설계

Reasoner는 materialization 방식으로 갑니다.
즉, 추론된 fact를 graph에 추가합니다.

```python
reasoner = Reasoner(schema)
inferred = reasoner.infer(graph)
graph.add_facts(inferred)
```

추론 fact는 source를 `inferred:rule_name`으로 둡니다.

### 7.1 subclass type inference

입력:

```text
T101 type TemperatureSensor
TemperatureSensor subClassOf Sensor
Sensor subClassOf Asset
```

출력:

```text
T101 type Sensor
T101 type Asset
```

### 7.2 inverse relation inference

입력:

```text
installedOn inverseOf hasSensor
T101 installedOn Reactor_01
```

출력:

```text
Reactor_01 hasSensor T101
```

### 7.3 transitive relation inference

입력:

```text
partOf transitive true
Pump_01 partOf Unit_A
Unit_A partOf Line_A
Line_A partOf Factory_01
```

출력:

```text
Pump_01 partOf Line_A
Pump_01 partOf Factory_01
Unit_A partOf Factory_01
```

### 7.4 symmetric relation inference

입력:

```text
connectedTo symmetric true
Pump_01 connectedTo Valve_01
```

출력:

```text
Valve_01 connectedTo Pump_01
```

### 7.5 domain/range type inference

입력:

```text
installedOn domain Sensor range Equipment
T999 installedOn Reactor_01
```

출력:

```text
T999 type Sensor
Reactor_01 type Equipment
```

주의:
이 추론은 편하지만, 잘못된 데이터에서 잘못된 type을 만들 수 있습니다. 옵션으로 두는 것을 추천합니다.

## 8. Query 설계

### 8.1 Basic pattern query

```python
g.query(subject="T101")
g.query(predicate="installedOn")
g.query(subject="T101", predicate="observes")
```

### 8.2 High-level helper

helper는 모두 `graph`를 첫 인자로 받습니다.

```python
def get_sensor_context(graph, sensor_id):
    equipment = graph.objects(sensor_id, "installedOn")
    variable = graph.objects(sensor_id, "observes")
    unit = graph.objects(sensor_id, "hasUnit")
    parents = set().union(*(get_all_parents(graph, e) for e in equipment))
    return {"types": ..., "equipment": equipment, "variable": variable,
            "unit": unit, "parents": parents}
```

v0.1에 구현된 helper(`ontology_core.query`):

```text
get_types(graph, entity_id)
get_sensor_context(graph, sensor_id)
get_equipment_sensors(graph, equipment_id)
get_all_parents(graph, entity_id, relation='partOf')
get_all_children(graph, entity_id, relation='partOf')
```

후속 backlog helper(v0.1 비범위):

```text
get_related_fault_modes(sensor_id)
find_sensors_by_variable_type(variable_class)
find_equipment_by_line(line_id)
```

### 8.3 Explain query

나중에 LLM과 붙일 때는 explain이 중요합니다.

```python
explain_path(graph, "T_A01_REACTOR_A01", "Factory_01", relation="partOf")
```

예상 출력:

```text
T_A01_REACTOR_A01 installedOn Reactor_A01
Reactor_A01 partOf Unit_A_Reaction
Unit_A_Reaction partOf Line_A
Line_A partOf Factory_01
```

## 9. Storage 설계

초기 storage는 3개면 충분합니다.

```text
factory_schema.yaml
factory_triples.csv
bad_triples.csv
```

나중 확장:

```text
JSONL export
SQLite adapter
NetworkX adapter
RDF/Turtle export
Neo4j Cypher export
```

### 9.1 CSV schema

```csv
subject,predicate,object,object_type,source
```

`object_type`은 다음 중 하나입니다.

```text
iri
literal
number
boolean
```

## 10. CLI 설계

선택 사항이지만 Codex 작업에 좋습니다.

```bash
python -m ontology_core.cli validate \
  --schema data/factory_schema.yaml \
  --facts data/factory_triples.csv

python -m ontology_core.cli infer \
  --schema data/factory_schema.yaml \
  --facts data/factory_triples.csv \
  --out runs/inferred_triples.csv

python -m ontology_core.cli query-sensor \
  --schema data/factory_schema.yaml \
  --facts data/factory_triples.csv \
  --sensor T_A01_REACTOR_A01
```

## 11. 테스트 시나리오

### Test 1. Loader

```text
schema class 개수 > 0
relation 개수 > 0
fact 개수 > 500
```

### Test 2. Type closure

```text
T_A01_REACTOR_A01 type TemperatureSensor
TemperatureSensor subClassOf Sensor
=> T_A01_REACTOR_A01 type Sensor
```

### Test 3. Inverse relation

```text
T_A01_REACTOR_A01 installedOn Reactor_A01
=> Reactor_A01 hasSensor T_A01_REACTOR_A01
```

### Test 4. Transitive partOf

```text
Reactor_A01 partOf Unit_A_Reaction
Unit_A_Reaction partOf Line_A
Line_A partOf Factory_01
=> Reactor_A01 partOf Factory_01
```

### Test 5. Validation bad data

`bad_triples.csv`를 로딩하면 아래 error가 나야 합니다.

```text
S_BAD_TEMP observes BadPressureVariable
TemperatureSensor가 PressureVariable을 observe함

S_ORPHAN has no installedOn
Sensor required relation missing

S_UNKNOWN_REL installedAt Reactor_A01
unknown relation installedAt
```

## 12. 구현 순서 제안

```text
Phase 1. model.py + graph.py
Phase 2. schema.py + loader.py
Phase 3. validator.py basic checks
Phase 4. reasoner.py subclass/inverse/transitive
Phase 5. query.py sensor context helper
Phase 6. storage.py export/import
Phase 7. cli.py
Phase 8. pytest 정리
```

## 13. Codex에게 주면 좋은 한 문장 지시

```text
이 문서와 data 폴더를 기준으로, RDF/OWL 전체 구현이 아니라 lightweight ontology graph engine을 Python으로 구현해 주세요. CSV/YAML loader, validation, inference, query helper, pytest를 포함해 주세요.
```
