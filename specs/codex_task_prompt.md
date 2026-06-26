# Codex Task Prompt

You are implementing a lightweight Python ontology graph engine.

Read these files first:

- AGENTS.md
- docs/SSOT.md
- docs/README.md
- docs/concepts/ontology_research.md
- docs/design/ontology_engine_design.md
- docs/data/factory_sample_data.md
- data/factory_schema.yaml
- data/factory_triples.csv
- data/bad_triples.csv

Implement a Python package named `ontology_core`.

Required features:

1. Dataclasses: `ClassDef`, `RelationDef`, `Fact`, `ValidationIssue`.
2. `OntologyGraph` with `add_fact`, `query`, `objects`, `subjects`, `has_fact`.
3. `SchemaRegistry` with class and relation lookup, superclass closure, subclass checks.
4. YAML schema loader and CSV fact loader.
5. Validator:
   - unknown relation
   - unknown class in type facts
   - domain mismatch
   - range mismatch
   - required relation missing
   - enum violation
   - sensor-variable compatibility violation
6. Reasoner:
   - subclass type inference
   - inverse relation materialization
   - transitive relation closure
   - symmetric relation materialization
7. Query helpers:
   - `get_sensor_context(sensor_id)`
   - `get_equipment_sensors(equipment_id)`
   - `get_all_parents(entity_id, relation="partOf")`
   - `get_all_children(entity_id, relation="partOf")`
8. Pytest tests using both normal and bad sample data.
9. Optional CLI commands: `validate`, `infer`, `query-sensor`.

Do not implement full RDF/OWL/SPARQL. This is a small educational engine.
Prefer clear, readable, typed Python over clever abstractions.
