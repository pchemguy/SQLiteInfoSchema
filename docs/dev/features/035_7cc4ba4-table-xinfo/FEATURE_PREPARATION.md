# Feature preparation record

## Identity and request

- Campaign `035_7cc4ba4` starts from `7cc4ba479bf579e1889899d081b27563fa054cf1` on `main`.
- Preparation branch `design-docs/035_7cc4ba4-table-xinfo` targets `main`. The intended implementation branch is `feature/035_7cc4ba4-table-xinfo`, from the published preparation baseline.
- The maintainer requested `~table_xinfo(schema, table)`, with results equivalent to `PRAGMA schema.table_xinfo(table)`.
- The [architecture](../../ARCHITECTURE.md), [decomposition](../../DECOMPOSITION.md), [specification](../../SPEC.md), [plan](../../PLAN.md), and [tasks](../../TASKS.md) supply the baseline. The [documentation checklist](FEATURE_DOCS_TASKS.md) owns the checkpoint status.

## Current control

- The maintainer selected autodoc onepass for this feature. This record preserves the completed preparation checkpoints. The first feature brief requires human acceptance. Later document checkpoints follow the selected mode and the applicable technical checks.
- Tracking is enabled. Verified [milestone 60 and all nine issues](https://github.com/pchemguy/SQLiteInfoSchema/milestone/60), including exact campaign markers, identifiers, and associations, before branch setup.
- The maintainer accepted the feature brief with “OK. finish docs and implement”. This also authorizes advancing through final package QC and Phase 1 after the required preparation integration and tracking verification. Subsequent document approvals use the selected autodoc mode.

## Decisions and applicability

- The request fixes argument order and the native PRAGMA outcome. The brief proposes reuse of the existing schema-selector conventions and a required table name supplied as SQL text.
- SQLite was checked directly for same-named tables in different schemas, generated columns, names containing quotes, and the empty result for a missing table.

## Stage evidence

| Stage | Source and evidence |
| --- | --- |
| FDOCS-001 | Verified the published baseline, preparation branch, request scope, and tracking projection. Reused the existing [manual provenance directory](../../../ai-logs/AGENTS.md). |
| FDOCS-002 | [FEATURE.md](FEATURE.md), blob `b27c8b809d637abedf62f5cca894f14989655201`. Checked signature, native output, schema and table arguments, and existing trust and error contracts. Accepted by the maintainer. |
| FDOCS-003 | Compared the module, activation, trust and cursor boundaries in [ARCHITECTURE.md](../../ARCHITECTURE.md) with the delta. Reuse is sufficient under the selected autodoc mode. |
| FDOCS-004 | [Feature decomposition](FEATURE_DECOMPOSITION.md) defines the same-module registration, two hidden inputs, cursor ownership, and native PRAGMA. Accepted under autodoc. |
| FDOCS-005 | [Specification](FEATURE-SPEC.md) and [readiness review](FEATURE-SPEC-REVIEW-REPORT.md) cover result parity, target selection, input validation and authorization. Accepted under autodoc. |
| FDOCS-006 | [Delivery plan](FEATURE-PLAN.md) puts implementation and review in one phase with an explicit milestone dependency. Accepted under autodoc. |
| FDOCS-007 | Compared the [existing layout](../../layout.md) with the affected source, tests and documentation. [Combined plan and layout review](FEATURE-PLAN-REVIEW-REPORT.md) passes. Accepted under autodoc. |
| FDOCS-008 | [Feature tasks](FEATURE-TASKS.md) and [task review](FEATURE-TASKS-REVIEW-REPORT.md) map the acceptance cases to T-091 and T-092. Autodoc pass complete. The maintainer authorized the advance to package QC. |
| FDOCS-009 | [Package QC](FEATURE-QC-REPORT.md) confirms readiness for preparation integration. Default-branch integration and phase tracking remain pending. |

## Preparation integration

Preparation was integrated at `314d24c2211dd2cd3e641317ac68afd7c350fe5a`. Milestone 60 was verified closed, and milestones 61 and 62 and tasks T-091 and T-092 were read back with their phase label before implementation. See the [implementation report](IMPLEMENTATION-REPORT.md).
