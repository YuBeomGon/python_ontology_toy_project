# Examples

저장소 루트에서 실행 가능한 예제 스크립트입니다.

## load_factory.py

factory schema와 facts를 로딩해 규모를 요약 출력합니다.

```bash
python examples/load_factory.py
# classes=29 relations=22
# facts=1242
```

## query_sensor_context.py

inference를 적용한 graph 위에서 canonical 센서의 context를 조회해 출력합니다.

```bash
python examples/query_sensor_context.py
# sensor=T_A01_REACTOR_A01
# types: Asset, Sensor, TemperatureSensor, Thing
# equipment: Reactor_A01
# variable: Reactor_A01_Temperature
# unit: Celsius
# parents: Factory_01, Line_A, Unit_A_Reaction
```
