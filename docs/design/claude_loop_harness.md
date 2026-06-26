# Claude 자율 루프 하네스 설계 (`/loop /next-wbs`)

작성일: 2026-06-26

## 1. 배경과 목적

이 저장소는 Codex용으로 준비되었습니다(`AGENTS.md`, `specs/codex_task_prompt.md`).
문서, 샘플 데이터, WBS는 완비되어 있지만 실제 `ontology_core` 엔진 코드는 아직 scaffold(`__init__.py`)만 있습니다.

목적: **Claude Code에서 `/loop /next-wbs`로 `docs/planning/WBS.md`를 항목 단위로 자율 구현하는 최소 하네스를 만든다.**
하네스는 ontology 엔진 자체를 구현하지 않습니다. 엔진은 루프가 WBS 순서대로 구현합니다.

## 2. 결정 사항

- 루프 방식: `/loop` + 커스텀 `/next-wbs` 슬래시 커맨드. tick당 WBS 1항목만 처리한다.
  - 비채택: autoresearch metric 루프, subagent 분업 (이 프로젝트는 결정적 스펙 구현이라 과함).
- `status.md`는 만들지 않는다. "현재 어디까지 / 다음 어디"의 정본은 `docs/planning/WBS.md`다.
  `docs/GOVERNANCE.md`의 SSOT 원칙(같은 상태를 두 곳에서 관리하지 않음)을 따른다.
- 배치 위치: 프로젝트 내부(`python_ontology_toy_project/`). 설계/플랜 문서는 GOVERNANCE 분류에 따라
  `docs/design/`(설계), `docs/planning/`(플랜)에 두고 `docs/README.md`에 색인한다.

## 3. 산출물

| # | 파일 | 역할 |
| --- | --- | --- |
| ① | `CLAUDE.md` | Claude 진입점. `@AGENTS.md` import + 루프 핵심 불변식 + 포인터(SSOT/WBS/verify/next-wbs) |
| ② | `.claude/commands/next-wbs.md` | 반복 단위 슬래시 커맨드. §4 계약을 명문화 |
| ③ | `.claude/settings.json` | 무인 실행용 권한 허용목록 |
| ④ | `scripts/verify.sh` | 단일 검증/metric 명령 (`pytest -q && ruff check .`) |
| ⑤ | `tests/test_acceptance.py` | SSOT §10 완료기준을 `xfail` 스코어보드로 인코딩 |
| + | git 정비 | 내부 repo 정상 init + 초기 커밋, 상위 repo는 nested repo를 `.gitignore` |

## 4. 반복 계약 (`/next-wbs`, tick당 1항목)

```
1. docs/planning/WBS.md를 읽어 의존성 순서상 다음 'Planned' 항목 1개를 고른다.
   - Planned가 없으면: scripts/verify.sh 전체 실행 + acceptance 스코어보드 확인.
     전부 green이면 "v0.1 DONE" 보고하고 루프 종료. 아니면 미해결 항목 보고.
2. 그 항목의 '완료 기준'을 검증하는 실패 테스트를 먼저 작성한다 (TDD).
3. 최소 구현을 한다. AGENTS.md 준수: 모듈 헤더, 타입힌트, 하드코딩 금지, DTO/로직 분리.
4. 검증 게이트: scripts/verify.sh (pytest -q && ruff check .).
5. green이면:
   - 해당 WBS 행 상태를 Done으로 바꾼다.
   - 동작이 바뀐 범위의 docs를 GOVERNANCE 규칙대로 동기화한다.
   - 가능하면 해당 acceptance 항목의 xfail을 해제한다.
   - git add -A && git commit (메시지에 WBS id 포함).
6. red이면: 제한된 시도 후 커밋하지 않고 blocker를 보고하며 정지한다.
7. 1항목만 처리하고 정지한다. 다음 tick에서 반복한다.
```

불변식:
- tick당 정확히 1항목.
- verify green 없이 Done 표시 금지.
- 문서 동기화 없이 완료 처리 금지(AGENTS.md 완료 조건).

## 5. 검증 게이트와 부트스트랩

- `scripts/verify.sh` = `python3 -m pytest -q && ruff check .`. 실패 시 non-zero exit.
- 최초 1회 부트스트랩: `python3 -m pip install -e ".[dev]"` (pytest, ruff 확보).
- `tests/test_acceptance.py`는 SSOT §10 중 **pytest로 검증 가능한 완료기준**을
  `pytest.mark.xfail`로 등록해 빌드를 green으로 유지하면서 진척(`x/N`)을 가시화한다.
  루프가 구현하며 xfail을 해제한다. (CLI 문서 명시, 문서 일치 같은 수기 검증 항목은 제외)

## 6. CLAUDE.md 로딩 주의

Claude Code는 작업 디렉토리와 그 상/하위의 `CLAUDE.md`를 로드한다.
따라서 루프는 `python_ontology_toy_project/` 안에서 실행하는 것을 권장한다.

## 7. 비범위

- autoresearch config, subagent 분업, 복잡한 hook, CI 파이프라인은 만들지 않는다.
- ontology 엔진(`model/graph/schema/...`) 구현은 하네스 범위가 아니라 루프의 산출물이다.

## 8. 하네스 완료 기준

- `/next-wbs` 1회 실행으로 WBS 1항목이 TDD 구현 + verify green + WBS Done + 커밋까지 진행된다.
- `/loop /next-wbs`로 연속 진행이 가능하다.
- 모든 Planned 소진 + acceptance 테스트 전체 통과 → "v0.1 DONE" 보고 후 종료한다.
