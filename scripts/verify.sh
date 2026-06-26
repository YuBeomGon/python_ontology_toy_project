#!/usr/bin/env bash
# scripts/verify.sh
# 단일 검증 게이트: 테스트와 린트를 순서대로 실행하고 실패 시 non-zero로 종료한다.
set -euo pipefail
cd "$(dirname "$0")/.."
python3 -m pytest -q
ruff check .
