"""
tests/test_cli.py
CLI 진입점 단위/smoke 테스트 (WBS-10).
"""

import subprocess
import sys

from ontology_core import cli


def test_help_runs_via_module() -> None:
    # 문서에 명시된 `python -m ontology_core.cli --help`가 종료코드 0으로 동작해야 한다.
    result = subprocess.run(
        [sys.executable, "-m", "ontology_core.cli", "--help"],
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0
    assert "usage" in result.stdout.lower()


def test_main_without_command_prints_help() -> None:
    # 서브커맨드 없이 호출하면 help를 보여주고 0을 반환한다(아직 등록된 명령 없음).
    assert cli.main([]) == 0
