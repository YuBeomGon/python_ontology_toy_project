# 예시 데이터 Recipe

## 0. 목적

이 문서는 `data/factory_schema.yaml`, `data/factory_triples.csv`, `data/bad_triples.csv`의 의미를 설명합니다.
Codex는 이 문서를 보고 loader, validator, reasoner, query helper를 구현하면 됩니다.

## 1. 데이터 도메인

예시 도메인은 작은 공장입니다.

```text
Factory_01
  Line_A
    Unit_A_Reaction
      Reactor_A01
      Pump_A01
      Valve_A01
      Tank_A01
      HeatExchanger_A01
    Unit_A_Separation
    Unit_A_Utility
  Line_B
  Line_C
```

각 설비에는 온도/압력/유량/진동 센서가 붙어 있습니다.
각 센서는 공정변수 하나를 관측합니다.

예:

```text
T_A01_REACTOR_A01 type TemperatureSensor
T_A01_REACTOR_A01 installedOn Reactor_A01
T_A01_REACTOR_A01 observes Reactor_A01_Temperature
Reactor_A01_Temperature type TemperatureVariable
```

## 2. schema 파일

`factory_schema.yaml`에는 class, relation, constraints가 들어 있습니다.

핵심 class:

```text
Asset
Equipment
Sensor
ProcessVariable
Event
FaultMode
Alarm
MaintenanceAction
```

핵심 relation:

```text
type
partOf
installedOn
hasSensor
observes
hasUnit
upstreamOf
downstreamOf
connectedTo
indicates
affects
hasSeverity
```

핵심 constraints:

```text
Sensor requires installedOn
Sensor requires observes
Sensor requires hasUnit
TemperatureSensor observes TemperatureVariable
PressureSensor observes PressureVariable
FlowSensor observes FlowVariable
VibrationSensor observes VibrationVariable
```

## 3. triples 파일

`factory_triples.csv`는 다음 컬럼을 가집니다.

```csv
subject,predicate,object,object_type,source
```

예:

```csv
T_A01_REACTOR_A01,type,TemperatureSensor,iri,generated
T_A01_REACTOR_A01,installedOn,Reactor_A01,iri,generated
T_A01_REACTOR_A01,observes,Reactor_A01_Temperature,iri,generated
T_A01_REACTOR_A01,hasUnit,Celsius,literal,generated
```

## 4. bad triples 파일

`bad_triples.csv`는 validator 테스트용입니다.
`bad_triples.csv`를 단독 로딩해 검증하면 의도된 5종 오류 코드가 모두 검출됩니다(acceptance 기준).

의도된 오류 row와 검출 코드:

```text
S_BAD_TEMP observes BadPressureVariable -> COMPATIBILITY_VIOLATION (TemperatureSensor가 PressureVariable 관측)
S_ORPHAN  (installedOn 누락)            -> REQUIRED_MISSING        (Sensor 필수 relation 누락)
S_UNKNOWN_REL installedAt Reactor_A01   -> UNKNOWN_RELATION        (미등록 relation)
A_BAD_ALARM hasSeverity Criticality999  -> ENUM_VIOLATION          (허용 severity 값 아님)
정의되지 않은 iri 참조(예: Reactor_A01) -> UNKNOWN_INSTANCE        (단독 로딩 시 미정의 instance 참조)
```

S_BAD_UNIT(`hasUnit=bar`)처럼 단위가 잘못된 row도 함께 들어 있습니다.

## 5. 추천 query 예시

### 5.1 센서 context 조회

```python
get_sensor_context(graph, "T_A01_REACTOR_A01")
```

기대 결과(inference 적용 시 types에 상위 class 포함):

```text
types: TemperatureSensor, Sensor, Asset, Thing
equipment: Reactor_A01
variable: Reactor_A01_Temperature
unit: Celsius
parents: Unit_A_Reaction, Line_A, Factory_01
```

### 5.2 설비에 붙은 센서 조회

```python
get_equipment_sensors(graph, "Reactor_A01")
```

기대 결과:

```text
T_A01_REACTOR_A01
P_A01_REACTOR_A01
F_A01_REACTOR_A01
V_A01_REACTOR_A01
```

단, 이 결과는 inverse inference를 돌린 뒤에는 `hasSensor`로도 찾을 수 있습니다.

### 5.3 line 아래 모든 설비 조회

```python
get_all_children(graph, "Line_A", relation="partOf")
```

기대 결과:

```text
Unit_A_Reaction
Unit_A_Separation
Unit_A_Utility
Reactor_A01
Pump_A01
Valve_A01
...
```

### 5.4 고장 후보 조회 (v0.1 비범위, backlog)

```python
find_fault_modes_for_sensor("T_A01_REACTOR_A01")  # 미구현 — 후속 backlog
```

기대 방향:

```text
센서가 observes하는 ProcessVariable을 찾는다.
ProcessVariable 또는 Equipment에 relatedFaultMode가 있는지 찾는다.
Alarm indicates FaultMode 관계도 탐색한다.
```

## 6. 구현 현황

위 schema/triples/bad triples를 다루는 엔진은 v0.1에서 모두 구현되었습니다.
구현 항목과 진행 상태는 `docs/planning/WBS.md`를, 공개 API는 `docs/SSOT.md` 9절을 따릅니다.

## 7. 데이터 크기

- `factory_schema.yaml`: 29개 class, 22개 relation
- `factory_triples.csv`: header 제외 1,242개 fact
- `bad_triples.csv`: header 제외 20개 fact

정본 수치는 `docs/SSOT.md` 6절을 따릅니다.

```bash
wc -l data/factory_triples.csv
```

## 8. 확장 아이디어

```text
1. fault event time-series window 연결
2. alarm threshold와 sensor observation 연결
3. maintenance action recommendation 추가
4. LLM tool wrapper 추가
5. RDF/Turtle export 추가
6. SQLite storage adapter 추가
7. NetworkX visualization 추가
```
