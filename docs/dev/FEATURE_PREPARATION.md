# Feature preparation record

## Identity and request

- Campaign `035_7cc4ba4` starts from `7cc4ba479bf579e1889899d081b27563fa054cf1` on `main`.
- Preparation branch `design-docs/035_7cc4ba4-table-xinfo` targets `main`. The intended implementation branch is `feature/035_7cc4ba4-table-xinfo`, from the published preparation baseline.
- The maintainer requested `~table_xinfo(schema, table)`, with results equivalent to `PRAGMA schema.table_xinfo(table)`.
- The [architecture](ARCHITECTURE.md), [decomposition](DECOMPOSITION.md), [specification](SPEC.md), [plan](PLAN.md), and [tasks](TASKS.md) supply the baseline. The [documentation checklist](FEATURE_DOCS_TASKS.md) owns the checkpoint status.

## Current control

- The maintainer selected autodoc onepass for this feature. The first feature brief requires human acceptance. Later document checkpoints follow the selected mode and the applicable technical checks.
- Tracking is enabled. Verified [milestone 60 and all nine issues](https://github.com/pchemguy/SQLiteInfoSchema/milestone/60), including exact campaign markers, identifiers, and associations, before branch setup.
- The next document checkpoint is acceptance of the [feature brief](FEATURE.md) in [FDOCS-002](https://github.com/pchemguy/SQLiteInfoSchema/issues/233).

## Decisions and applicability

- The request fixes argument order and the native PRAGMA outcome. The brief proposes reuse of the existing schema-selector conventions and a required table name supplied as SQL text.
- SQLite was checked directly for same-named tables in different schemas, generated columns, names containing quotes, and the empty result for a missing table.

## Stage evidence

| Stage | Source and evidence |
| --- | --- |
| FDOCS-001 | Verified the published baseline, preparation branch, request scope, and tracking projection. Reused the existing [manual provenance directory](../ai-logs/AGENTS.md). |
| FDOCS-002 | [FEATURE.md](FEATURE.md), blob `b27c8b809d637abedf62f5cca894f14989655201`. Checked signature, native output, schema and table arguments, and existing trust and error contracts. Human acceptance pending. |

## Pending transitions

FDOCS-001 is published and closed. The brief awaits human acceptance before dependent preparation.
