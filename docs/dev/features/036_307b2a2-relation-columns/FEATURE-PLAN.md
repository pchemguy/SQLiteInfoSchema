# Delivery plan for companion relation column metadata

## Phase 1 — Relation column metadata

| Milestone | Deliverable and exit evidence | Prerequisite |
| --- | --- | --- |
| 1.1 Relation column metadata | Register the two companion queries and public views. Verify native results, schema defaults, visibility, authorization, and activation. Update usage and comparison SQL. | Relation helpers, `"~table_xinfo"`, and companion ownership. |
| 1.2 Phase review | Verify the complete phase and release package, and incorporate the accepted documentation. | Milestone 1.1 verified and closed. |

## Layout and distribution

Extend `src/infoschema.c`, the catalog, activation and interface checks under `infoschema/tests/`, and the usage and reference SQL in `README.md` and `docs/dev/spec/shortcuts.md`. Rebuild with both Linux startup activation configurations and publish the tracked source and checksum from the integrated release commit.
