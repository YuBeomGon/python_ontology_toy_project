"""
ontology_core/schema.py
SchemaRegistry: class/relation/constraint 정의를 등록하고 조회한다.
class 계층(superclass closure, subclass 판정)과 constraint 조회는 후속 작업에서 확장한다.
"""

from ontology_core.model import (
    AllowedObjectClassConstraint,
    ClassDef,
    EnumValueConstraint,
    RelationDef,
    RequiredRelationConstraint,
)


class SchemaRegistry:
    """ontology schema(class/relation/constraint) 등록소."""

    def __init__(self) -> None:
        self.classes: dict[str, ClassDef] = {}
        self.relations: dict[str, RelationDef] = {}
        self.required_relations: list[RequiredRelationConstraint] = []
        self.enum_values: list[EnumValueConstraint] = []
        self.compatibility_rules: list[AllowedObjectClassConstraint] = []

    def add_class(self, class_def: ClassDef) -> None:
        self.classes[class_def.id] = class_def

    def get_class(self, class_id: str) -> ClassDef | None:
        return self.classes.get(class_id)

    def add_relation(self, relation_def: RelationDef) -> None:
        self.relations[relation_def.id] = relation_def

    def get_relation(self, relation_id: str) -> RelationDef | None:
        return self.relations.get(relation_id)

    def add_required_relation(self, constraint: RequiredRelationConstraint) -> None:
        self.required_relations.append(constraint)

    def add_enum_value(self, constraint: EnumValueConstraint) -> None:
        self.enum_values.append(constraint)

    def add_compatibility_rule(self, constraint: AllowedObjectClassConstraint) -> None:
        self.compatibility_rules.append(constraint)

    def get_all_superclasses(self, class_id: str) -> set[str]:
        # class_id의 모든 상위 class를 전이적으로 모은다(자기 자신 제외, cycle 안전).
        result: set[str] = set()
        to_visit: list[str] = list(self._parent_ids(class_id))
        while to_visit:
            current = to_visit.pop()
            if current in result:
                continue
            result.add(current)
            to_visit.extend(self._parent_ids(current))
        return result

    def is_subclass_of(self, child: str, parent: str) -> bool:
        # 자기 자신도 subclass로 본다(reflexive). 그 외에는 상위 class 집합으로 판정한다.
        if child == parent:
            return True
        return parent in self.get_all_superclasses(child)

    def _parent_ids(self, class_id: str) -> frozenset[str]:
        class_def = self.classes.get(class_id)
        return class_def.parent_ids if class_def is not None else frozenset()
