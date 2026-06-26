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
1. `docs/planning/WBS.md`의 **§5 WBS 표**를 읽고, 의존성 순서상 '상태' 칼럼이 `Planned`인 **첫 작업 행(WBS-x.y)**을 고른다. (§3의 상태 정의 표는 작업이 아니므로 무시한다.)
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
