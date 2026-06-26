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
정상 데이터와 함께 로딩하면 validation issue가 발생해야 합니다.

의도된 오류:

```text
1. S_BAD_TEMP는 TemperatureSensor인데 PressureVariable을 observes한다.
2. S_ORPHAN은 Sensor인데 installedOn이 없다.
3. S_UNKNOWN_REL은 installedAt이라는 알 수 없는 relation을 사용한다.
4. S_BAD_UNIT은 TemperatureSensor인데 unit이 bar이다.
5. A_BAD_ALARM은 Alarm인데 severity 값이 Criticality999이다.
```

## 5. 추천 query 예시

### 5.1 센서 context 조회

```python
get_sensor_context("T_A01_REACTOR_A01")
```

기대 결과:

```text
sensor: T_A01_REACTOR_A01
sensor_type: TemperatureSensor
equipment: Reactor_A01
equipment_type: Reactor
variable: Reactor_A01_Temperature
variable_type: TemperatureVariable
unit: Celsius
parents: Unit_A_Reaction -> Line_A -> Factory_01
```

### 5.2 설비에 붙은 센서 조회

```python
get_equipment_sensors("Reactor_A01")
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
get_all_children("Line_A", relation="partOf")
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

### 5.4 고장 후보 조회

```python
find_fault_modes_for_sensor("T_A01_REACTOR_A01")
```

기대 방향:

```text
센서가 observes하는 ProcessVariable을 찾는다.
ProcessVariable 또는 Equipment에 relatedFaultMode가 있는지 찾는다.
Alarm indicates FaultMode 관계도 탐색한다.
```

## 6. Codex 구현 체크리스트

```text
[ ] YAML schema parse
[ ] CSV triples parse
[ ] Fact object 생성
[ ] class hierarchy closure 계산
[ ] domain/range validation
[ ] required relation validation
[ ] compatibility rule validation
[ ] enum validation
[ ] inverse inference
[ ] transitive inference
[ ] symmetric inference
[ ] query helper 구현
[ ] bad_triples.csv 테스트
```

## 7. 데이터 크기

현재 샘플 데이터는 `factory_triples.csv`에 수백 줄 이상의 triple을 포함합니다.
행 수는 파일을 읽어서 확인하면 됩니다.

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
