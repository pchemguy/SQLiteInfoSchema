# Feature preparation record

## Identity and request

- Campaign `036_307b2a2` starts from `307b2a2f34acc0516a1620631d3ce9e201e3da45` on `main`.
- Preparation branch `design-docs/036_307b2a2-relation-columns` targets `main`. The intended implementation branch is `feature/036_307b2a2-relation-columns`, from the published preparation baseline.
- The maintainer requested `"~tables_columns"(schema)` and `"~views_columns"(schema)` built from the catalog listings and `"~table_xinfo"`, with corresponding public views for `main`.
- The [architecture](../../ARCHITECTURE.md), [decomposition](../../DECOMPOSITION.md), [specification](../../SPEC.md), [plan](../../PLAN.md), and [implementation tasks](../../TASKS.md) supply the baseline. The [feature documentation tasks](FEATURE_DOCS_TASKS.md) record the preparation checkoffs.

## Current control

- The maintainer accepted the first feature brief and selected autodoc onepass with “OK. Switch to autodoc and implement”. The maintainer subsequently directed “Do not implement” and “Stop at next checkpoint”. Preparation paused at the published FDOCS-004 decomposition checkpoint. The maintainer resumed with “OK, resume interrupted campaign and implement”. Autodoc remains selected, with package QC, preparation integration and implementation authorized.
- Tracking is enabled. [Milestone 63](https://github.com/pchemguy/SQLiteInfoSchema/milestone/63) and each of its nine issue associations were read back before branch setup. [FDOCS-001](https://github.com/pchemguy/SQLiteInfoSchema/issues/245) records the opening checkpoint.

## Decisions and applicability

- The requested output includes a relation name and the seven native `table_xinfo` columns. The public targets are fixed to `main`.
- The supplied table query uses the view listing. The accepted brief uses `"~tables"` for table membership, consistent with the helper and result column names. The view query uses `"~views"`.
- The baseline shell executed both correlated joins with `trusted_schema=0`. It returned a generated column for a main table and the attached view's own column when it had the same name as a main view.

## Stage evidence

| Stage | Source and evidence |
| --- | --- |
| FDOCS-001 | Verified the published baseline, branch target, feature scope, current document ownership, and nine hosted associations. Reused the [manual provenance directory](../../../ai-logs/AGENTS.md). |
| FDOCS-002 | [FEATURE.md](FEATURE.md), blob `8b8d4aa6d62e6bcfd6f7bd5651396b3815e6b1a0`. Checked helper names, native projection, schema defaults, visibility, and the main view targets. Accepted by the maintainer. |
| FDOCS-003 | Compared [ARCHITECTURE.md](../../ARCHITECTURE.md) with the accepted delta. The current companion token, named module, pragma and cursor boundaries accommodate both helpers. Reuse is accepted under autodoc. |
| FDOCS-004 | [Component design](FEATURE_DECOMPOSITION.md) describes companion ownership, qualified provider calls, schema projection and view activation. Accepted under autodoc. |
| FDOCS-005 | The [specification](FEATURE-SPEC.md) and [review](FEATURE-SPEC-REVIEW-REPORT.md) define both source pairings, output columns, schema defaults, and visibility and authority behavior. Accepted under autodoc. |
| FDOCS-006 | The [plan](FEATURE-PLAN.md) defines one phase with an explicit implementation and verification dependency. Accepted under autodoc. |
| FDOCS-007 | Compared the [existing layout](../../layout.md) with the affected source, tests and references. The [combined review](FEATURE-PLAN-REVIEW-REPORT.md) passes. Accepted under autodoc. |
| FDOCS-008 | [T-093 and T-094](FEATURE-TASKS.md) cover implementation and review. The [task review](FEATURE-TASKS-REVIEW-REPORT.md) passes. The maintainer authorized advancing to package QC and implementation. |
| FDOCS-009 | [Whole-package QC](FEATURE-QC-REPORT.md) passes. Published preparation integration and phase activation remain pending. |

## Preparation integration

Preparation was integrated and verified at `8c1bbddb32d6ff8548b020308d957b83681e23c6`. Milestone 63 closed and both Phase 1 milestones and task associations were read back before implementation. See the [implementation report](IMPLEMENTATION-REPORT.md).
