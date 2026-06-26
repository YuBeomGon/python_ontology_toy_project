# 문서 색인

이 디렉터리는 Python Ontology Toy Project의 문서를 역할별로 관리합니다.
현재 정본 문서는 `docs/SSOT.md`입니다.

## 빠른 진입점

- [SSOT](SSOT.md): 프로젝트 범위, 용어, 아키텍처, 완료 기준의 현재 정본
- [문서 거버넌스](GOVERNANCE.md): 문서 작성, 이동, 갱신 원칙
- [WBS](planning/WBS.md): 스캐폴딩부터 v0.1 완료까지의 작업 분해

## 상세 문서

- [온톨로지 리서치](concepts/ontology_research.md): RDF/OWL/SHACL 개념과 이 프로젝트의 축소 구현 방향
- [엔진 설계](design/ontology_engine_design.md): `ontology_core` 패키지 구조와 API 설계
- [샘플 데이터](data/factory_sample_data.md): `factory_schema.yaml`, `factory_triples.csv`, `bad_triples.csv` 설명
- [Claude 루프 하네스 설계](design/claude_loop_harness.md): `/loop /next-wbs` 자율 구현 하네스 설계
- [하네스 구현 플랜](planning/claude_loop_harness_plan.md): 하네스 구축 단계별 구현 플랜

## 의사결정 기록

- [ADR-0001 문서 거버넌스](decisions/ADR-0001-doc-governance.md)
- [ADR-0002 코어 패키지 범위](decisions/ADR-0002-core-package-scope.md)

## 운영 규칙

새로운 설명은 먼저 `docs/SSOT.md`에 둘지, 상세 문서에 둘지 결정합니다.
정본과 충돌하는 중복 설명은 만들지 않고 링크로 연결합니다.
