"""
ontology_core/cli.py
factory ontology graph 엔진의 CLI 진입점.
build_parser가 공통 구조를 만들고, 각 서브커맨드(validate 등)가 자신의 parser와 핸들러를 등록한다.
infer/query-sensor 서브커맨드는 후속 작업에서 추가한다.
"""

import argparse

from ontology_core.graph import OntologyGraph
from ontology_core.loader import load_facts, load_schema
from ontology_core.query import get_sensor_context
from ontology_core.reasoner import infer
from ontology_core.storage import export_csv
from ontology_core.validator import validate

# query-sensor가 출력하는 context 항목 순서(get_sensor_context의 key와 일치).
_SENSOR_CONTEXT_FIELDS = ("types", "equipment", "variable", "unit", "parents")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="ontology_core.cli",
        description="factory ontology graph 엔진 CLI",
    )
    subparsers = parser.add_subparsers(dest="command", metavar="command")
    _add_validate_command(subparsers)
    _add_infer_command(subparsers)
    _add_query_sensor_command(subparsers)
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


def _add_infer_command(subparsers: argparse._SubParsersAction) -> None:
    cmd = subparsers.add_parser("infer", help="추론된 triple을 CSV로 생성한다")
    cmd.add_argument("--schema", required=True, help="YAML schema 경로")
    cmd.add_argument("--facts", required=True, help="CSV facts 경로")
    cmd.add_argument("--out", required=True, help="추론 결과를 저장할 CSV 경로")
    cmd.set_defaults(func=_cmd_infer)


def _cmd_infer(args: argparse.Namespace) -> int:
    # schema+facts로 추론한 새 fact만 모아 --out CSV로 저장한다(원본 fact는 포함하지 않는다).
    schema = load_schema(args.schema)
    graph = load_facts(args.facts)
    inferred_facts = infer(graph, schema)
    inferred_graph = OntologyGraph()
    inferred_graph.add_facts(inferred_facts)
    export_csv(inferred_graph, args.out)
    print(f"inferred={len(inferred_facts)} out={args.out}")
    return 0


def _add_query_sensor_command(subparsers: argparse._SubParsersAction) -> None:
    cmd = subparsers.add_parser("query-sensor", help="센서의 context를 출력한다")
    cmd.add_argument("--schema", required=True, help="YAML schema 경로")
    cmd.add_argument("--facts", required=True, help="CSV facts 경로")
    cmd.add_argument("--sensor", required=True, help="조회할 sensor id")
    cmd.set_defaults(func=_cmd_query_sensor)


def _cmd_query_sensor(args: argparse.Namespace) -> int:
    # inference를 적용한 graph 위에서 sensor context를 조회해 항목별로 출력한다.
    schema = load_schema(args.schema)
    graph = load_facts(args.facts)
    graph.add_facts(infer(graph, schema))
    context = get_sensor_context(graph, args.sensor)
    print(f"sensor={args.sensor}")
    for field in _SENSOR_CONTEXT_FIELDS:
        print(f"{field}: {', '.join(sorted(context[field]))}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
