"""
ontology_core/loader.py
data 파일을 도메인 객체로 읽어들이는 loader.
load_schema는 YAML schema를 SchemaRegistry로 변환한다.
CSV fact loader(load_facts)는 후속 작업(WBS-5.2)에서 추가한다.
"""

from pathlib import Path
from typing import Any

import yaml

from ontology_core.model import (
    AllowedObjectClassConstraint,
    ClassDef,
    EnumValueConstraint,
    RelationDef,
    RequiredRelationConstraint,
)
from ontology_core.schema import SchemaRegistry


def load_schema(path: str | Path) -> SchemaRegistry:
    # YAML schema(classes/relations/constraints)를 SchemaRegistry로 적재한다.
    with Path(path).open(encoding="utf-8") as stream:
        raw: dict[str, Any] = yaml.safe_load(stream) or {}

    registry = SchemaRegistry()
    for class_id, body in (raw.get("classes") or {}).items():
        registry.add_class(_parse_class(class_id, body))
    for relation_id, body in (raw.get("relations") or {}).items():
        registry.add_relation(_parse_relation(relation_id, body))
    _load_constraints(registry, raw.get("constraints") or {})
    return registry


def _parse_class(class_id: str, body: dict[str, Any] | None) -> ClassDef:
    # YAML의 parent는 단일 상위 class. 없으면 빈 집합으로 둔다.
    body = body or {}
    parent = body.get("parent")
    parent_ids = frozenset({parent}) if parent else frozenset()
    return ClassDef(
        id=class_id,
        label=body.get("label"),
        parent_ids=parent_ids,
        description=body.get("description"),
    )


def _parse_relation(relation_id: str, body: dict[str, Any] | None) -> RelationDef:
    body = body or {}
    return RelationDef(
        id=relation_id,
        domain=body.get("domain"),
        range=body.get("range"),
        inverse_of=body.get("inverse_of"),
        transitive=body.get("transitive", False),
        symmetric=body.get("symmetric", False),
        functional=body.get("functional", False),
        description=body.get("description"),
    )


def _load_constraints(registry: SchemaRegistry, constraints: dict[str, Any]) -> None:
    for item in constraints.get("required_relations", []) or []:
        registry.add_required_relation(
            RequiredRelationConstraint(
                target_class=item["target_class"],
                predicate=item["predicate"],
                min_count=item.get("min_count", 1),
                max_count=item.get("max_count"),
            )
        )
    for item in constraints.get("enum_values", []) or []:
        registry.add_enum_value(
            EnumValueConstraint(
                target_class=item["target_class"],
                predicate=item["predicate"],
                allowed_values=frozenset(item["allowed_values"]),
            )
        )
    for item in constraints.get("compatibility_rules", []) or []:
        registry.add_compatibility_rule(
            AllowedObjectClassConstraint(
                subject_class=item["subject_class"],
                predicate=item["predicate"],
                object_class=item["object_class"],
            )
        )
