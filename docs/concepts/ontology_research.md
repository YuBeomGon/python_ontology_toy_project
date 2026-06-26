# 온톨로지 리서치 노트

## 0. 이 문서의 목적

이 문서는 “온톨로지를 파이썬으로 직접 구현하는 토이 프로젝트”를 시작하기 전에 알아야 할 개념을 정리한 자료입니다.
표준 RDF/OWL/SHACL을 그대로 쓰자는 문서가 아니라, 표준이 어떤 문제를 풀려고 만들어졌는지 이해하고, 그 핵심을 파이썬 토이 엔진으로 재현하기 위한 리서치입니다.

## 1. 온톨로지를 한 문장으로 정의하면

온톨로지는 특정 도메인의 세계를 다음 요소로 표현하는 의미 모델입니다.

```text
개념 Class
관계 Relation / Property
실제 개체 Instance / Individual
사실 Fact / Triple
제약 Constraint
추론 Rule / Inference
질의 Query
```

공장 예시로 바꾸면 다음과 같습니다.

```text
TemperatureSensor is-a Sensor
T101 type TemperatureSensor
T101 installedOn Reactor_01
T101 observes ReactorTemperature
Reactor_01 partOf Line_A
partOf is transitive
installedOn domain Sensor
installedOn range Equipment
```

이때 중요한 점은 `T101.installed_on = Reactor_01` 같은 파이썬 속성 하나가 아니라, `installedOn`이라는 관계 자체가 의미를 가진다는 점입니다.

## 2. RDF의 핵심: triple graph

RDF는 지식을 다음 구조로 표현합니다.

```text
subject - predicate - object
```

예:

```text
T101 installedOn Reactor_01
T101 observes ReactorTemperature
Reactor_01 partOf Line_A
```

RDF Primer는 subject와 object가 그래프의 node가 되고 predicate가 arc가 된다고 설명합니다. 또한 같은 resource가 여러 triple에서 반복적으로 쓰이기 때문에 triple들이 연결된 graph가 됩니다.

토이 프로젝트에서 반드시 가져올 핵심은 이것입니다.

```text
지식을 object attribute로만 저장하지 말고, fact/triple store에 저장한다.
```

참고:
- W3C RDF 1.1 Primer: https://www.w3.org/TR/rdf11-primer/

## 3. OWL의 핵심: class, property, individual, reasoning

OWL은 RDF보다 더 풍부한 온톨로지 언어입니다. OWL 2 Primer는 OWL에서 세계의 객체를 individual, 범주를 class, 관계를 property라고 부릅니다. property는 object property, datatype property, annotation property 등으로 나뉩니다.

토이 프로젝트에서는 OWL 전체를 구현하지 않습니다. 대신 아래 작은 부분만 구현합니다.

```text
Class
subClassOf
Instance type
Relation domain/range
Relation inverseOf
Relation characteristic: transitive, symmetric, functional 정도
간단한 type inference
```

예:

```text
TemperatureSensor subClassOf Sensor
T101 type TemperatureSensor
=> T101 type Sensor 추론
```

예:

```text
partOf characteristic transitive
Pump_03 partOf Skid_01
Skid_01 partOf Line_A
=> Pump_03 partOf Line_A 추론
```

참고:
- W3C OWL 2 Primer: https://www.w3.org/TR/owl2-primer/

## 4. SHACL의 핵심: validation

OWL이 주로 의미와 추론에 초점을 둔다면, SHACL은 RDF graph가 특정 조건을 만족하는지 검증하는 쪽에 가깝습니다.

예를 들어 공장 센서 데이터에서는 다음 검증이 필요합니다.

```text
Sensor는 반드시 installedOn 관계를 가져야 한다.
Sensor는 반드시 observes 관계를 가져야 한다.
TemperatureSensor는 TemperatureVariable만 observe해야 한다.
PressureSensor는 PressureVariable만 observe해야 한다.
unit은 allowed enum 중 하나여야 한다.
```

토이 프로젝트에서는 SHACL 문법을 그대로 구현하지 않고, `factory_schema.yaml` 안에 간단한 constraints를 정의합니다.

참고:
- W3C SHACL Recommendation: https://www.w3.org/TR/shacl/
- W3C SHACL 1.2 Core: https://www.w3.org/TR/shacl12-core/

## 5. RDFLib가 주는 힌트

RDFLib는 파이썬에서 RDF graph를 만들고, triple을 추가하고, SPARQL로 질의할 수 있는 라이브러리입니다. RDFLib 문서는 triple 생성, graph 탐색, SPARQL query, persistence 같은 항목을 제공합니다.

이 프로젝트에서는 RDFLib를 바로 쓰지 않아도 됩니다. 다만 설계 감각은 참고할 수 있습니다.

```python
from rdflib import Graph

g = Graph()
g.add((subject, predicate, object))
for row in g.query("SELECT ..."):
    ...
```

우리 토이 프로젝트도 비슷하게 갑니다.

```python
g = OntologyGraph()
g.add_fact("T101", "installedOn", "Reactor_01")
g.query(subject="T101")
g.infer()
g.validate()
```

참고:
- RDFLib docs: https://rdflib.readthedocs.io/

## 6. 파이썬 객체 상속과 온톨로지 class의 차이

파이썬 상속:

```python
class TemperatureSensor(Sensor):
    pass
```

이건 코드 재사용과 객체 생성 구조입니다.

온톨로지 class:

```text
TemperatureSensor subClassOf Sensor
T101 type TemperatureSensor
```

이건 논리적 분류와 추론 가능한 지식입니다.

둘은 유사하지만 다릅니다.

파이썬 상속은 다음에 강합니다.

```text
실행 로직
메서드 재사용
시뮬레이터 객체
API wrapper
상태 변경
```

온톨로지 그래프는 다음에 강합니다.

```text
관계 탐색
데이터 검증
다중 분류
추론
질의
저장/교환
LLM tool context 제공
```

따라서 이 프로젝트는 도메인 객체를 파이썬 class로 하드코딩하기보다, 지식을 아래 구조로 표현합니다.

```text
ClassDef
RelationDef
Instance
Fact
Constraint
Rule
```

## 7. 이 프로젝트에서 구현하지 않을 것

처음부터 너무 크게 가지 않기 위해 아래는 구현하지 않습니다.

```text
완전한 RDF parser
완전한 OWL DL reasoner
SPARQL 전체 문법
blank node
IRI normalization 전체
datatype reasoning 전체
분산 graph store
동시성 제어
대용량 index optimization
```

대신 작은 subset을 확실히 구현합니다.

```text
CSV/YAML load
in-memory triple store
pattern matching query
domain/range validation
required relation validation
subclass closure
inverse relation materialization
transitive relation closure
simple explain
JSON/CSV export
```

## 8. 공장/센서 도메인을 예제로 쓰는 이유

공장 센서 도메인은 온톨로지 실습에 좋습니다.

이유:

```text
설비 계층이 있다: Factory > Line > Unit > Equipment
센서가 설비에 붙는다: Sensor installedOn Equipment
센서가 변수를 관측한다: Sensor observes ProcessVariable
변수 타입이 있다: TemperatureVariable, PressureVariable, FlowVariable
고장과 알람이 있다: Alarm indicates FaultMode
관계 탐색이 자연스럽다: upstreamOf, downstreamOf, connectedTo
검증이 가능하다: TemperatureSensor는 TemperatureVariable을 observe해야 한다
```

따라서 이 프로젝트는 `factory_triples.csv`를 샘플 데이터로 사용합니다.

## 9. 최종적으로 얻고 싶은 감각

이 프로젝트를 끝내면 다음 감각을 얻는 것이 목표입니다.

```text
1. 온톨로지는 단순 class 상속이 아니라 relation graph라는 것
2. 지식을 코드가 아니라 데이터로 표현할 수 있다는 것
3. schema, facts, constraints, rules를 분리할 수 있다는 것
4. query와 reasoning을 직접 구현하면 RDF/OWL의 필요성이 이해된다는 것
5. LLM agent와 붙일 때 ontology가 world model / verifier 역할을 할 수 있다는 것
```

## 10. 한 줄 결론

이 프로젝트는 표준 온톨로지 도구를 대체하려는 것이 아닙니다.
목표는 RDF/OWL/SHACL의 핵심 아이디어를 파이썬으로 작게 구현해보면서, 온톨로지가 왜 별도 언어와 저장소로 발전했는지 체감하는 것입니다.
