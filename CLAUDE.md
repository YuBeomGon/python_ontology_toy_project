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
