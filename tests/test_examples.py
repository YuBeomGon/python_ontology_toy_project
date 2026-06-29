"""
tests/test_examples.py
examples/ 스크립트가 실제로 실행되는지 검증하는 smoke 테스트 (WBS-10).
"""

import subprocess
import sys
from pathlib import Path

EXAMPLES_DIR = Path(__file__).resolve().parents[1] / "examples"


def _run(script: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(EXAMPLES_DIR / script)],
        capture_output=True,
        text=True,
        check=False,
    )


def test_load_factory_example_runs() -> None:
    result = _run("load_factory.py")
    assert result.returncode == 0, result.stderr
    # schema(class/relation)와 facts가 로딩되었음을 출력으로 확인한다.
    assert "classes" in result.stdout
    assert "facts" in result.stdout


def test_query_sensor_context_example_runs() -> None:
    result = _run("query_sensor_context.py")
    assert result.returncode == 0, result.stderr
    # canonical 센서의 context 핵심 요소가 출력되어야 한다.
    assert "T_A01_REACTOR_A01" in result.stdout
    assert "Reactor_A01" in result.stdout
