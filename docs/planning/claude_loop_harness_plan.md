# Claude 자율 루프 하네스 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** `/loop /next-wbs`로 `docs/planning/WBS.md`를 항목 단위로 자율 구현할 수 있는 최소 하네스를 구축한다.

**Architecture:** Claude 진입점(`CLAUDE.md`)이 기존 `AGENTS.md` 원칙을 import하고, 반복 단위 슬래시 커맨드(`/next-wbs`)가 WBS를 읽어 tick당 1항목을 TDD로 구현·검증·커밋한다. 단일 검증 게이트(`scripts/verify.sh`)와 acceptance 스코어보드(`tests/test_acceptance.py`)가 진척/완료 신호를 제공한다.

**Tech Stack:** Python 3.11+, pytest, ruff, bash, git, Claude Code (슬래시 커맨드 + settings + CLAUDE.md import).

## Global Constraints

- Python `>=3.11`. 런타임 의존성은 `PyYAML>=6.0`만. dev 의존성은 `pytest>=8.0`, `ruff>=0.6`.
- ruff: `line-length = 100`, `target-version = py311`, lint select `["E", "F", "I", "UP"]`.
- 모든 Python 파일 최상단에 모듈 헤더를 둔다: `"""<파일경로>\n<용도>"""`.
- 하드코딩 금지(임계값/경로/모델명/타임아웃/플래그). 단 테스트 전용 고정값은 허용.
- 온톨로지 지식은 schema/fact 데이터로 표현하고 Python class 계층에 박지 않는다.
- 상태 정본은 `docs/planning/WBS.md`, 범위/완료기준 정본은 `docs/SSOT.md`. 별도 status 파일을 만들지 않는다.
- 문서 동기화: 동작이 바뀌면 관련 docs를 같은 커밋에서 갱신한다(문서 미갱신은 미완료).
- 모든 명령은 프로젝트 루트(`python_ontology_toy_project/`)에서 실행한다.

---

### Task 1: 저장소 초기화와 부트스트랩

내부 `.git`은 비어있는(커밋 0) 실패한 init 흔적이고, git은 외부 repo로 resolve된다. toy 프로젝트를 독립 git repo로 정상화하고, 핸드오프 scaffold + 하네스 스펙을 첫 커밋으로 남긴다.

**Files:**
- Delete: `python_ontology_toy_project/.git` (빈 디렉토리), `python_ontology_toy_project/.codex`, `python_ontology_toy_project/.agents` (빈 placeholder)
- Create: `python_ontology_toy_project/.gitignore`

- [ ] **Step 1: 내부 .git이 비어있어 삭제해도 안전한지 확인**

Run: `ls -A .git; echo "---"; ls -A .codex .agents`
Expected: 셋 다 출력이 비어있음(내용 없음). 비어있지 않으면 중단하고 사용자에게 보고.

- [ ] **Step 2: 빈 placeholder/실패한 git 제거 후 독립 repo로 init**

```bash
rm -rf .git
rmdir .codex .agents
git init -b main
```
Run 후: `git rev-parse --show-toplevel`
Expected: `.../python_ontology_toy_project` (외부 repo가 아니라 자기 자신)

- [ ] **Step 3: .gitignore 작성**

Create `python_ontology_toy_project/.gitignore`:
```gitignore
__pycache__/
*.py[cod]
*.egg-info/
.pytest_cache/
.ruff_cache/
.venv/
runs/
```

- [ ] **Step 4: dev 도구 설치(멱등) 및 기준 검증**

```bash
python3 -m pip install -e ".[dev]"
python3 -m pytest -q
ruff check .
```
Expected: 설치 성공, `1 passed`, `All checks passed!` (ruff)

- [ ] **Step 5: 초기 커밋**

```bash
git add -A
git commit -m "chore: initialize repo with handoff scaffold and loop harness spec"
```
Run 후: `git log --oneline`
Expected: 커밋 1개 표시

---

### Task 2: 검증 게이트 `scripts/verify.sh`

루프와 CLAUDE.md가 참조할 단일 metric 명령. 테스트와 린트를 순서대로 실행하고 실패 시 non-zero로 종료한다.

**Files:**
- Create: `python_ontology_toy_project/scripts/verify.sh`

**Interfaces:**
- Produces: `bash scripts/verify.sh` — pytest + ruff를 실행, 성공 시 exit 0, 실패 시 non-zero.

- [ ] **Step 1: verify.sh 작성**

Create `python_ontology_toy_project/scripts/verify.sh`:
```bash
#!/usr/bin/env bash
# scripts/verify.sh
# 단일 검증 게이트: 테스트와 린트를 순서대로 실행하고 실패 시 non-zero로 종료한다.
set -euo pipefail
cd "$(dirname "$0")/.."
python3 -m pytest -q
ruff check .
```

- [ ] **Step 2: 실행 권한 부여**

```bash
chmod +x scripts/verify.sh
```

- [ ] **Step 3: 문법 검사**

Run: `bash -n scripts/verify.sh`
Expected: 출력 없음(문법 OK)

- [ ] **Step 4: 실행하여 green 확인**

Run: `bash scripts/verify.sh; echo "exit=$?"`
Expected: `1 passed` + `All checks passed!` + `exit=0`

- [ ] **Step 5: 커밋**

```bash
git add scripts/verify.sh
git commit -m "build: add single verify gate (pytest + ruff)"
```

---

### Task 3: acceptance 스코어보드 `tests/test_acceptance.py`

SSOT(docs/SSOT.md) 10절의 pytest 검증 가능 완료기준을 인코딩한다. 미구현 기준은 `xfail`로 등록해 빌드를 green으로 유지하고, 루프가 구현하며 마커를 제거해 실제 게이트로 승격한다. import 기준(이미 통과)만 일반 테스트로 둔다.

**Files:**
- Create: `python_ontology_toy_project/tests/test_acceptance.py`

**Interfaces:**
- Produces (목표 API 계약 — 루프가 이 시그니처에 맞춰 구현):
  - `ontology_core.loader.load_schema(path) -> SchemaRegistry` (`.classes`, `.relations` 보유)
  - `ontology_core.loader.load_facts(path) -> OntologyGraph`
  - `OntologyGraph.query(subject=None, predicate=None, object_=None) -> list[Fact]`
  - `OntologyGraph.objects(subject, predicate) -> set[str]`
  - `OntologyGraph.has_fact(subject, predicate, object_) -> bool`
  - `OntologyGraph.add_facts(facts) -> None`
  - `ontology_core.validator.validate(graph, schema) -> list[ValidationIssue]` (`.severity`, `.code`)
  - `ontology_core.reasoner.infer(graph, schema) -> list[Fact]`
  - `ontology_core.query.get_sensor_context(graph, sensor_id) -> dict` (키 `equipment`: set)
  - `ontology_core.query.get_equipment_sensors(graph, equipment_id) -> set[str]`
  - `ontology_core.storage.export_csv(graph, path) -> None`, `export_jsonl(graph, path) -> None`

- [ ] **Step 1: 스코어보드 테스트 파일 작성**

Create `python_ontology_toy_project/tests/test_acceptance.py`:
```python
"""
tests/test_acceptance.py
docs/SSOT.md 10절 완료기준을 pytest로 표현한 진척 스코어보드.
미구현 기준은 xfail로 등록해 빌드를 green으로 유지하고,
루프(/next-wbs)가 구현하면 해당 @XFAIL 마커를 제거해 실제 게이트로 승격한다.
"""

from pathlib import Path

import pytest

DATA_DIR = Path(__file__).resolve().parents[1] / "data"

XFAIL = pytest.mark.xfail(
    reason="ontology_core 미구현 - 루프가 구현하며 xfail 제거", strict=False
)


def test_package_imports() -> None:
    import ontology_core

    assert ontology_core.__version__


@XFAIL
def test_schema_loads_classes_and_relations() -> None:
    from ontology_core.loader import load_schema

    schema = load_schema(DATA_DIR / "factory_schema.yaml")
    assert len(schema.classes) == 29
    assert len(schema.relations) == 22


@XFAIL
def test_factory_triples_load_count() -> None:
    from ontology_core.loader import load_facts

    graph = load_facts(DATA_DIR / "factory_triples.csv")
    assert len(graph.query()) == 1242


@XFAIL
def test_bad_triples_load_count() -> None:
    from ontology_core.loader import load_facts

    graph = load_facts(DATA_DIR / "bad_triples.csv")
    assert len(graph.query()) == 20


@XFAIL
def test_normal_data_has_no_validation_errors() -> None:
    from ontology_core.loader import load_facts, load_schema
    from ontology_core.validator import validate

    schema = load_schema(DATA_DIR / "factory_schema.yaml")
    graph = load_facts(DATA_DIR / "factory_triples.csv")
    errors = [i for i in validate(graph, schema) if i.severity == "error"]
    assert errors == []


@XFAIL
def test_bad_data_detects_at_least_five_error_codes() -> None:
    from ontology_core.loader import load_facts, load_schema
    from ontology_core.validator import validate

    schema = load_schema(DATA_DIR / "factory_schema.yaml")
    graph = load_facts(DATA_DIR / "bad_triples.csv")
    codes = {i.code for i in validate(graph, schema) if i.severity == "error"}
    assert len(codes) >= 5


@XFAIL
def test_subclass_type_inference() -> None:
    from ontology_core.loader import load_facts, load_schema
    from ontology_core.reasoner import infer

    schema = load_schema(DATA_DIR / "factory_schema.yaml")
    graph = load_facts(DATA_DIR / "factory_triples.csv")
    graph.add_facts(infer(graph, schema))
    assert "Sensor" in graph.objects("T_A01_REACTOR_A01", "type")


@XFAIL
def test_inverse_relation_inference() -> None:
    from ontology_core.loader import load_facts, load_schema
    from ontology_core.reasoner import infer

    schema = load_schema(DATA_DIR / "factory_schema.yaml")
    graph = load_facts(DATA_DIR / "factory_triples.csv")
    graph.add_facts(infer(graph, schema))
    assert graph.has_fact("Reactor_A01", "hasSensor", "T_A01_REACTOR_A01")


@XFAIL
def test_transitive_relation_inference() -> None:
    from ontology_core.loader import load_facts, load_schema
    from ontology_core.reasoner import infer

    schema = load_schema(DATA_DIR / "factory_schema.yaml")
    graph = load_facts(DATA_DIR / "factory_triples.csv")
    graph.add_facts(infer(graph, schema))
    assert "Factory_01" in graph.objects("Reactor_A01", "partOf")


@XFAIL
def test_symmetric_relation_inference() -> None:
    from ontology_core.loader import load_facts, load_schema
    from ontology_core.reasoner import infer

    schema = load_schema(DATA_DIR / "factory_schema.yaml")
    graph = load_facts(DATA_DIR / "factory_triples.csv")
    graph.add_facts(infer(graph, schema))
    assert graph.has_fact("Pump_A01", "connectedTo", "Reactor_A01")


@XFAIL
def test_sensor_context() -> None:
    from ontology_core.loader import load_facts
    from ontology_core.query import get_sensor_context

    graph = load_facts(DATA_DIR / "factory_triples.csv")
    ctx = get_sensor_context(graph, "T_A01_REACTOR_A01")
    assert "Reactor_A01" in ctx["equipment"]


@XFAIL
def test_equipment_sensors() -> None:
    from ontology_core.loader import load_facts, load_schema
    from ontology_core.query import get_equipment_sensors
    from ontology_core.reasoner import infer

    schema = load_schema(DATA_DIR / "factory_schema.yaml")
    graph = load_facts(DATA_DIR / "factory_triples.csv")
    graph.add_facts(infer(graph, schema))
    assert "T_A01_REACTOR_A01" in get_equipment_sensors(graph, "Reactor_A01")


@XFAIL
def test_csv_export_roundtrip(tmp_path: Path) -> None:
    from ontology_core.loader import load_facts
    from ontology_core.storage import export_csv

    graph = load_facts(DATA_DIR / "factory_triples.csv")
    out = tmp_path / "out.csv"
    export_csv(graph, out)
    reloaded = load_facts(out)
    assert len(reloaded.query()) == len(graph.query())


@XFAIL
def test_jsonl_export(tmp_path: Path) -> None:
    from ontology_core.loader import load_facts
    from ontology_core.storage import export_jsonl

    graph = load_facts(DATA_DIR / "factory_triples.csv")
    out = tmp_path / "out.jsonl"
    export_jsonl(graph, out)
    assert sum(1 for _ in out.open()) == len(graph.query())
```

- [ ] **Step 2: 빌드가 green인지 확인 (xfail은 실패가 아님)**

Run: `python3 -m pytest -q`
Expected: `1 passed, 13 xfailed` (정확히는 `... passed, ... xfailed`, 실패/에러 0). exit 0.

- [ ] **Step 3: 린트 확인**

Run: `ruff check .`
Expected: `All checks passed!`

- [ ] **Step 4: 커밋**

```bash
git add tests/test_acceptance.py
git commit -m "test: add acceptance scoreboard as xfail markers"
```

---

### Task 4: Claude 진입점 `CLAUDE.md`

Claude Code는 `CLAUDE.md`만 자동 로드한다. 기존 `AGENTS.md` 원칙을 import하고 루프 핵심 불변식과 포인터를 둔다.

**Files:**
- Create: `python_ontology_toy_project/CLAUDE.md`

- [ ] **Step 1: CLAUDE.md 작성**

Create `python_ontology_toy_project/CLAUDE.md`:
```markdown
# CLAUDE.md

이 파일은 Claude Code 진입점입니다. 작업 원칙 정본은 아래 import한 AGENTS.md입니다.

@AGENTS.md

## 정본과 색인
- 범위/완료기준 정본(SSOT): docs/SSOT.md
- 작업 큐(상태 정본): docs/planning/WBS.md
- 문서 운영 규칙: docs/GOVERNANCE.md
- 엔진 설계: docs/design/ontology_engine_design.md
- 하네스 설계: docs/design/claude_loop_harness.md

## 자율 루프
- 반복 실행: `/loop /next-wbs` (tick당 WBS 1항목)
- 단일 검증: `bash scripts/verify.sh` (= pytest -q && ruff check .)

## 루프 핵심 불변식 (AGENTS.md 요약)
- tick당 정확히 1개 WBS 항목만 구현하고 정지한다.
- verify가 green이 아니면 WBS를 Done으로 표시하지 않는다.
- 동작이 바뀌면 관련 docs를 같은 커밋에서 동기화한다(문서 미갱신은 미완료).
- 새 Python 파일 최상단에 모듈 헤더(경로/용도)를 둔다.
- 임계값/경로/모델명/타임아웃 등을 하드코딩하지 않는다.
- 지식은 schema/fact 데이터로 표현하고 Python class 계층에 박지 않는다.
```

- [ ] **Step 2: AGENTS.md import 경로 확인**

Run: `test -f AGENTS.md && echo "AGENTS.md present"`
Expected: `AGENTS.md present` (import 대상이 같은 디렉토리에 존재)

- [ ] **Step 3: 커밋**

```bash
git add CLAUDE.md
git commit -m "docs: add CLAUDE.md entrypoint importing AGENTS.md"
```

---

### Task 5: 권한 허용목록 `.claude/settings.json`

무인 `/loop` 실행 중 권한 프롬프트로 멈추지 않도록 루프-타임 명령을 허용한다.

**Files:**
- Create: `python_ontology_toy_project/.claude/settings.json`

- [ ] **Step 1: settings.json 작성**

Create `python_ontology_toy_project/.claude/settings.json`:
```json
{
  "permissions": {
    "allow": [
      "Bash(python3 -m pytest:*)",
      "Bash(python3 -m pip install:*)",
      "Bash(ruff:*)",
      "Bash(bash scripts/verify.sh:*)",
      "Bash(git add:*)",
      "Bash(git commit:*)",
      "Bash(git status:*)",
      "Bash(git log:*)",
      "Bash(git diff:*)",
      "Bash(python3 -c:*)"
    ]
  }
}
```

- [ ] **Step 2: JSON 유효성 검사**

Run: `python3 -m json.tool .claude/settings.json > /dev/null && echo "valid json"`
Expected: `valid json`

- [ ] **Step 3: 커밋**

```bash
git add .claude/settings.json
git commit -m "chore: add permission allowlist for autonomous loop"
```

---

### Task 6: 반복 단위 커맨드 `.claude/commands/next-wbs.md`

하네스의 핵심. tick당 WBS 1항목을 TDD로 구현·검증·문서동기화·커밋하는 절차를 명문화한다.

**Files:**
- Create: `python_ontology_toy_project/.claude/commands/next-wbs.md`

- [ ] **Step 1: next-wbs 커맨드 작성**

Create `python_ontology_toy_project/.claude/commands/next-wbs.md`:
```markdown
---
description: WBS에서 다음 Planned 항목 1개를 TDD로 구현하고 검증·문서동기화·커밋한다
allowed-tools: Read, Edit, Write, Bash
---

당신은 이 프로젝트 자율 구현 루프의 한 tick을 실행합니다.
작업 원칙은 CLAUDE.md(및 import된 AGENTS.md), 범위는 docs/SSOT.md,
작업 큐는 docs/planning/WBS.md를 따릅니다.

## 이번 tick 규칙 (반드시 준수)
- WBS 항목을 **정확히 1개만** 처리하고 정지합니다.
- `bash scripts/verify.sh`가 green이 아니면 WBS를 Done으로 바꾸지 않습니다.
- 동작이 바뀌면 관련 docs를 **같은 커밋**에서 동기화합니다. 문서 미갱신은 미완료입니다.
- 새 Python 파일에는 모듈 헤더(경로/용도)를 두고, 하드코딩을 피합니다.

## 절차
1. `docs/planning/WBS.md`를 읽고, 의존성 순서상 상태가 `Planned`인 **첫 항목**을 고른다.
   - `Planned`가 없으면: `bash scripts/verify.sh`와 `python3 -m pytest -q`를 실행한다.
     전부 통과하고 `tests/test_acceptance.py`에 남은 xfail이 없으면 "✅ v0.1 DONE"을 보고하고 종료한다.
     아니면 남은 실패/xfail을 보고하고 종료한다.
2. 고른 항목 ID와 '완료 기준'을 한 줄로 announce 한다.
3. 그 완료 기준을 검증하는 **실패하는 테스트**를 `tests/`에 먼저 작성하고,
   `python3 -m pytest <새 테스트> -q`로 실패(red)를 확인한다.
4. `docs/design/ontology_engine_design.md`를 참고해 **최소 구현**을 한다.
   AGENTS.md 원칙(모듈 헤더, 타입힌트, DTO/로직 분리, 하드코딩 금지)을 지킨다.
5. `bash scripts/verify.sh`를 실행한다 (pytest + ruff).
6. green이면:
   a. `docs/planning/WBS.md`의 해당 행 상태를 `Done`으로 바꾼다.
   b. 동작이 바뀐 범위의 docs(SSOT/design/data 등)를 GOVERNANCE 규칙대로 동기화한다.
   c. 이번 항목이 `tests/test_acceptance.py`의 어떤 기준을 충족시키면, 그 테스트의 `@XFAIL` 줄을 제거한다.
   d. `git add -A && git commit -m "feat(WBS-<id>): <요약>"` 한다.
   e. 한 일과 다음 Planned 항목을 2~3줄로 보고한다.
7. red이면: 최대 3회까지 수정한다. 그래도 실패하면 **커밋하지 말고** 막힌 지점과 원인을 보고하고 정지한다.
8. 이번 tick은 여기서 끝낸다. 다음 항목으로 진행하지 않는다.
```

- [ ] **Step 2: frontmatter 유효성 간이 확인**

Run: `head -4 .claude/commands/next-wbs.md`
Expected: 첫 줄 `---`, `description:`/`allowed-tools:` 포함, 4번째 줄 `---`

- [ ] **Step 3: 커밋**

```bash
git add .claude/commands/next-wbs.md
git commit -m "feat: add /next-wbs loop iteration command"
```

---

### Task 7: 하네스 스모크 검증

엔진 코드를 작성하지 않고, 하네스 구성요소가 모두 올바른지 최종 확인한다. 실제 루프 구동(`/loop /next-wbs`)은 사용자가 수행한다.

**Files:** (없음 — 검증만)

- [ ] **Step 1: 전체 검증 게이트 실행**

Run: `bash scripts/verify.sh; echo "exit=$?"`
Expected: pytest green(`... passed, ... xfailed`) + ruff `All checks passed!` + `exit=0`

- [ ] **Step 2: 하네스 파일 존재/유효성 일괄 확인**

```bash
test -f CLAUDE.md && \
python3 -m json.tool .claude/settings.json > /dev/null && \
test -f .claude/commands/next-wbs.md && \
test -x scripts/verify.sh && \
grep -q "@AGENTS.md" CLAUDE.md && \
echo "harness OK"
```
Expected: `harness OK`

- [ ] **Step 3: WBS 다음 항목 식별 가능 여부 확인 (루프 진입점 sanity)**

Run: `grep -n "Planned" docs/planning/WBS.md | head -1`
Expected: 첫 `Planned` 행(= WBS-2.1 ontology DTO 정의)이 출력됨

- [ ] **Step 4: 커밋 히스토리 확인**

Run: `git log --oneline`
Expected: 핸드오프 초기화부터 하네스 파일들까지 순차 커밋이 보임

---

## Self-Review

**1. Spec coverage** (`docs/design/claude_loop_harness.md` 대조):
- §3 산출물 ① CLAUDE.md → Task 4 ✓ / ② next-wbs.md → Task 6 ✓ / ③ settings.json → Task 5 ✓ / ④ verify.sh → Task 2 ✓ / ⑤ test_acceptance.py → Task 3 ✓ / git 정비 → Task 1 ✓
- §4 반복 계약 → Task 6 커맨드 본문에 1:1 반영 ✓
- §5 검증 게이트/부트스트랩 → Task 2 + Task 1 Step 4 ✓
- §7 비범위(autoresearch/subagent/hook/CI 미생성, 엔진 미구현) → 플랜에 해당 task 없음 ✓
- §8 하네스 완료기준 → Task 7 스모크로 검증, 실제 1-tick 구동은 사용자 몫으로 명시 ✓
- 빈 .codex/.agents 삭제 → Task 1 Step 2 ✓

**2. Placeholder scan:** TBD/TODO/"적절히"류 없음. 모든 코드 step에 완전한 코드/명령/기대출력 포함 ✓

**3. Type consistency:** Task 3가 정의한 목표 API(`load_schema`/`load_facts`/`validate`/`infer`/`get_sensor_context`/`get_equipment_sensors`/`export_csv`/`export_jsonl`, `graph.query/objects/has_fact/add_facts`)는 docs/design 및 SSOT §9 API 목록과 일치. 이후 루프 구현이 따를 계약으로 고정 ✓
```
