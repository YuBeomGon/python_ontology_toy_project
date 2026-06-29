"""
tests/test_cli.py
CLI 진입점 단위/smoke 테스트 (WBS-10).
"""

import subprocess
import sys
from pathlib import Path

from ontology_core import cli
from ontology_core.loader import load_facts

DATA_DIR = Path(__file__).resolve().parents[1] / "data"
SCHEMA = DATA_DIR / "factory_schema.yaml"
GOOD_FACTS = DATA_DIR / "factory_triples.csv"
BAD_FACTS = DATA_DIR / "bad_triples.csv"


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
    # 서브커맨드 없이 호출하면 help를 보여주고 0을 반환한다.
    assert cli.main([]) == 0


def test_validate_command_clean_data_returns_zero(capsys) -> None:
    code = cli.main(["validate", "--schema", str(SCHEMA), "--facts", str(GOOD_FACTS)])
    out = capsys.readouterr().out
    assert code == 0
    assert "0" in out  # error 0건 보고


def test_validate_command_bad_data_reports_issues(capsys) -> None:
    code = cli.main(["validate", "--schema", str(SCHEMA), "--facts", str(BAD_FACTS)])
    out = capsys.readouterr().out
    # 오류가 있으면 nonzero exit code로 알리고 issue를 출력한다.
    assert code != 0
    assert "error" in out.lower()


def test_infer_command_writes_inferred_csv(tmp_path: Path) -> None:
    out = tmp_path / "inferred.csv"
    code = cli.main(
        ["infer", "--schema", str(SCHEMA), "--facts", str(GOOD_FACTS), "--out", str(out)]
    )
    assert code == 0
    assert out.exists()
    # inferred CSV를 다시 로딩하면 transitive/inverse 추론 fact가 들어 있어야 한다.
    inferred = load_facts(out)
    assert inferred.has_fact("Reactor_A01", "partOf", "Factory_01")
    assert inferred.has_fact("Reactor_A01", "hasSensor", "T_A01_REACTOR_A01")


def test_query_sensor_command_prints_context(capsys) -> None:
    code = cli.main(
        ["query-sensor", "--schema", str(SCHEMA), "--facts", str(GOOD_FACTS),
         "--sensor", "T_A01_REACTOR_A01"]
    )
    out = capsys.readouterr().out
    assert code == 0
    # 센서 context의 핵심 요소(설치 설비/관측 변수/단위)가 출력에 나타나야 한다.
    assert "Reactor_A01" in out
    assert "Reactor_A01_Temperature" in out
    assert "Celsius" in out
