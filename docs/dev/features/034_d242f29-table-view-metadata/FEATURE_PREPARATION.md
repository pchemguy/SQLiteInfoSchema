# Feature preparation record

## Identity and request

- Campaign `034_d242f29` starts from `d242f29b6b929b210e3e4ddb577e21bfd9e75d1a` on `main`.
- Preparation branch `design-docs/034_d242f29-table-view-metadata` targets `main`. The intended implementation branch is `feature/034_d242f29-table-view-metadata`, from the published preparation baseline.
- The maintainer requested extending the companion `"~tables"` and `"~views"` helpers with two SQL projections that join `pragma_table_list` to the selected schema's catalog. The projections supply object metadata, preserve catalog SQL text, read the owning companion's `hide_system`, and order tables by type and name and views by name.
- Baseline owners are the [architecture](../../ARCHITECTURE.md), [decomposition](../../DECOMPOSITION.md), [specification](../../SPEC.md), [plan](../../PLAN.md), and [tasks](../../TASKS.md). The [documentation checklist](FEATURE_DOCS_TASKS.md) owns preparation checkoffs.

## Current control

- The maintainer accepted the revised brief and directed autodoc onepass and implementation on 5 December 2026. Delivery uses strict scope. The implementation direction includes package QC and integration after the pass.
- Tracking is enabled. Verified [milestone 57 and all nine stage issues](https://github.com/pchemguy/SQLiteInfoSchema/milestone/57), including each issue's campaign and task markers and milestone association, before branch setup.
- Technical review applies to each preapproved preparation stage. The execution boundary is the accepted feature implementation and phase exit.

## Decisions and applicability

- The initial request provides the field lists, ordering, schema restriction, and `hide_system` predicate for both helpers. During brief review the maintainer requested adding `type` to `"~views"`, giving both helpers the same visible column layout.
- The brief proposes applying the projection change to the two companion helpers, with the public views retaining their current `name, sql` projections. Direct consumers of the helpers receive a wider row shape.

## Stage evidence

| Stage | Source and evidence |
| --- | --- |
| FDOCS-001 | Verified the published baseline, preparation branch and scope, and tracking projection. Reused the existing [manual provenance directory](../../../ai-logs/AGENTS.md). |
| FDOCS-002 | Revised FEATURE blob f06bdb0c4a19a5670d61d89b9bd4cfe4999d766c accepted by the maintainer. Both projections include type. The maintainer selected autodoc and directed implementation. |
| FDOCS-003 | Existing [architecture](../../ARCHITECTURE.md) supplies activation, helper, cursor, and stats boundaries. The change adds metadata within those boundaries. |
| FDOCS-004 | [Component design](FEATURE_DECOMPOSITION.md) reuses the token and cursor lifecycle and records metadata source, target selector and configuration ownership. Accepted under autodoc. |
| FDOCS-005 | [Specification](FEATURE-SPEC.md) and [review](FEATURE-SPEC-REVIEW-REPORT.md) cover exact shapes, row membership, compatibility and acceptance. Ready under autodoc. |
| FDOCS-006 | [Delivery plan](FEATURE-PLAN.md) defines one bounded phase and two milestones with observable exits. Accepted under autodoc. |
| FDOCS-007 | The [layout](../../layout.md) supplies the source, test and consumer-document owners. The combined [plan and layout review](FEATURE-PLAN-REVIEW-REPORT.md) is Ready under autodoc. |
| FDOCS-008 | [Implementation tasks](FEATURE-TASKS.md) and [review](FEATURE-TASKS-REVIEW-REPORT.md) establish T-089 then T-090. The autodoc pass is complete. The request to implement authorizes the dependent package QC and preparation integration. |
| FDOCS-009 | [Package review](FEATURE-QC-REPORT.md) is Ready. Verify and publish preparation integration before activating the implementation phase. |

## Integration evidence

The preparation package was integrated in `117c0310fef9b340fa4a6ccbabe286a042f7783f`. The published merge was verified before [milestone 57](https://github.com/pchemguy/SQLiteInfoSchema/milestone/57) closed. The [implementation report](IMPLEMENTATION-REPORT.md) records the dependent phase.
