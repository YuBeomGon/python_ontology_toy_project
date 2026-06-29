"""
ontology_core/cli.py
factory ontology graph 엔진의 CLI 진입점.
build_parser가 공통 구조를 만들고, 각 서브커맨드(validate 등)가 자신의 parser와 핸들러를 등록한다.
infer/query-sensor 서브커맨드는 후속 작업에서 추가한다.
"""

import argparse

from ontology_core.loader import load_facts, load_schema
from ontology_core.validator import validate


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="ontology_core.cli",
        description="factory ontology graph 엔진 CLI",
    )
    subparsers = parser.add_subparsers(dest="command", metavar="command")
    _add_validate_command(subparsers)
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    handler = getattr(args, "func", None)
    if handler is None:
        # 명령이 생략되면 사용법을 안내한다.
        parser.print_help()
        return 0
    return handler(args)


def _add_validate_command(subparsers: argparse._SubParsersAction) -> None:
    cmd = subparsers.add_parser("validate", help="schema 기준으로 facts를 검증한다")
    cmd.add_argument("--schema", required=True, help="YAML schema 경로")
    cmd.add_argument("--facts", required=True, help="CSV facts 경로")
    cmd.set_defaults(func=_cmd_validate)


def _cmd_validate(args: argparse.Namespace) -> int:
    # facts를 schema로 검증하고 issue를 출력한다. error가 1건이라도 있으면 nonzero를 반환한다.
    schema = load_schema(args.schema)
    graph = load_facts(args.facts)
    issues = validate(graph, schema)
    errors = [issue for issue in issues if issue.severity == "error"]
    for issue in issues:
        print(f"{issue.severity} {issue.code}: {issue.message}")
    print(f"errors={len(errors)} warnings={len(issues) - len(errors)}")
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
