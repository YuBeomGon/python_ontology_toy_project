"""
ontology_core/schema.py
SchemaRegistry: class/relation/constraint 정의를 등록하고 조회한다.
class 계층(superclass closure, subclass 판정)과 constraint 조회는 후속 작업에서 확장한다.
"""

from ontology_core.model import ClassDef, RelationDef


class SchemaRegistry:
    """ontology schema(class/relation/constraint) 등록소."""

    def __init__(self) -> None:
        self.classes: dict[str, ClassDef] = {}
        self.relations: dict[str, RelationDef] = {}

    def add_class(self, class_def: ClassDef) -> None:
        self.classes[class_def.id] = class_def

    def get_class(self, class_id: str) -> ClassDef | None:
        return self.classes.get(class_id)

    def add_relation(self, relation_def: RelationDef) -> None:
        self.relations[relation_def.id] = relation_def

    def get_relation(self, relation_id: str) -> RelationDef | None:
        return self.relations.get(relation_id)
