"""
ontology_core/cli.py
factory ontology graph 엔진의 CLI 진입점.
기본 구조(parser/main)와 subparsers 인프라만 두고,
validate/infer/query-sensor 서브커맨드 핸들러는 후속 작업에서 등록한다.
"""

import argparse


def build_parser() -> argparse.ArgumentParser:
    # 서브커맨드는 후속 작업이 add_subparsers 객체에 추가하고,
    # set_defaults(func=...)로 핸들러를 연결한다.
    parser = argparse.ArgumentParser(
        prog="ontology_core.cli",
        description="factory ontology graph 엔진 CLI",
    )
    parser.add_subparsers(dest="command", metavar="command")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    handler = getattr(args, "func", None)
    if handler is None:
        # 등록된 서브커맨드가 없거나 명령이 생략되면 사용법을 안내한다.
        parser.print_help()
        return 0
    return handler(args)


if __name__ == "__main__":
    raise SystemExit(main())
