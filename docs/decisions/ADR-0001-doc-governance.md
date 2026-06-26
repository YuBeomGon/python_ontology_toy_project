# ADR-0001: 문서 거버넌스와 SSOT 도입

## 상태

Accepted

## 배경

프로젝트 초기 상태에는 `README.md`, `docs/01_ontology_research.md`, `docs/02_python_code_design.md`, `docs/03_sample_data_recipe.md`, `specs/codex_task_prompt.md`가 존재했습니다.
각 문서가 유용하지만, 구현이 시작되면 범위와 완료 기준이 여러 곳에서 중복될 위험이 있습니다.

## 결정

문서 정본은 `docs/SSOT.md`로 둡니다.
`README.md`는 프로젝트 입구와 문서 색인 역할에 집중합니다.
상세 문서는 역할별 하위 디렉터리로 분리합니다.

```text
docs/
  README.md
  SSOT.md
  GOVERNANCE.md
  concepts/
  design/
  data/
  decisions/
  planning/
```

작업 원칙은 루트 `AGENTS.md`에 둡니다.

## 결과

- 새 작업자는 `README.md`와 `docs/README.md`에서 필요한 문서를 찾습니다.
- 프로젝트 범위와 완료 기준은 `docs/SSOT.md`에서 확인합니다.
- 정책 변경이나 범위 변경은 ADR로 남깁니다.
- 중복 설명은 줄이고 링크 중심으로 관리합니다.

## 대안

기존 `docs/02_python_code_design.md`를 정본으로 유지할 수 있었습니다.
하지만 이 문서는 구현 설계에 집중하므로, 범위와 운영 원칙까지 담는 정본 역할에는 맞지 않습니다.
