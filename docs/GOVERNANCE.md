# 문서 거버넌스

## 1. 목적

이 문서는 프로젝트 문서의 역할, 정본 위치, 갱신 규칙을 정의합니다.
목표는 같은 정책이 여러 문서에 중복되어 서로 다른 설명으로 갈라지는 일을 막는 것입니다.

## 2. 문서 역할

| 문서 | 역할 |
| --- | --- |
| `README.md` | 프로젝트 입구, 빠른 시작, 문서 색인 |
| `AGENTS.md` | 작업자와 에이전트가 따라야 할 실행 원칙 |
| `docs/README.md` | docs 내부 색인 |
| `docs/SSOT.md` | 프로젝트 범위, 용어, 아키텍처, 완료 기준의 정본 |
| `docs/GOVERNANCE.md` | 문서 운영 규칙 |
| `docs/concepts/` | 배경 개념과 리서치 |
| `docs/design/` | 구현 설계와 API 구조 |
| `docs/data/` | 샘플 데이터와 스키마 설명 |
| `docs/decisions/` | ADR 형식의 의사결정 기록 |
| `docs/planning/` | WBS, 계획, 진행 상태 |

## 3. SSOT 규칙

- 프로젝트의 현재 범위와 완료 기준은 `docs/SSOT.md`에 둡니다.
- 상세 설명은 역할별 상세 문서에 둡니다.
- 다른 문서에는 정본 설명을 반복하지 않고 링크합니다.
- 중복 설명이 필요해 보이면 먼저 `docs/SSOT.md` 또는 상세 문서 중 어디가 정본인지 결정합니다.

## 4. 변경 규칙

- 코드 동작이 바뀌면 관련 README와 docs를 같은 작업에서 갱신합니다.
- schema, validation, inference, query 동작이 바뀌면 `docs/SSOT.md`와 `docs/design/ontology_engine_design.md`를 확인합니다.
- 샘플 데이터 구조나 의도된 validation 오류가 바뀌면 `docs/data/factory_sample_data.md`를 갱신합니다.
- 작업 원칙이 바뀌면 `AGENTS.md`와 이 문서를 함께 확인합니다.
- 완료된 WBS 항목은 `docs/planning/WBS.md`의 상태를 갱신합니다.

## 5. ADR 규칙

다음 변경은 ADR을 남깁니다.

- 정본 문서 위치 변경
- v0.1 범위 변경
- 공개 API 변경
- validation 또는 inference 정책 변경
- storage/CLI 범위 변경
- 외부 라이브러리 도입

ADR 파일명은 `docs/decisions/ADR-0000-short-title.md` 형식을 사용합니다.

## 6. Legacy 문서 처리

기존 문서를 이동하거나 대체할 때는 다음 중 하나를 선택합니다.

- 새 위치로 이동하고 링크를 갱신합니다.
- 오래된 설명을 삭제하고 정본 문서로 링크합니다.
- 보존 가치가 있지만 현재 정본이 아니면 `docs/archive/`로 이동합니다.

현재 동작과 충돌하는 legacy 설명은 완료 상태로 보지 않습니다.

## 7. 검토 체크리스트

문서 변경 후 다음을 확인합니다.

- 새 문서가 `docs/README.md`에 연결되어 있습니다.
- 정본 내용이 `docs/SSOT.md`와 충돌하지 않습니다.
- 같은 정책이 두 곳 이상에 자세히 반복되지 않습니다.
- 코드 예시와 실제 코드 시그니처가 일치합니다.
- WBS 상태가 실제 작업 상태와 맞습니다.
