# Feature preparation record

## Identity and request

- Campaign `034_d242f29` starts from `d242f29b6b929b210e3e4ddb577e21bfd9e75d1a` on `main`.
- Preparation branch `design-docs/034_d242f29-table-view-metadata` targets `main`. The intended implementation branch is `feature/034_d242f29-table-view-metadata`, from the published preparation baseline.
- The maintainer requested extending the companion `"~tables"` and `"~views"` helpers with two SQL projections that join `pragma_table_list` to the selected schema's catalog. The projections supply object metadata, preserve catalog SQL text, read the owning companion's `hide_system`, and order tables by type and name and views by name.
- Baseline owners are the [architecture](ARCHITECTURE.md), [decomposition](DECOMPOSITION.md), [specification](SPEC.md), [plan](PLAN.md), and [tasks](TASKS.md). The [documentation checklist](FEATURE_DOCS_TASKS.md) owns preparation checkoffs.

## Current control

- Interactive single-pass preparation covers companion table and view metadata. Delivery uses strict scope.
- Tracking is enabled. Verified [milestone 57 and all nine stage issues](https://github.com/pchemguy/SQLiteInfoSchema/milestone/57), including each issue's campaign and task markers and milestone association, before branch setup.
- The next checkpoint is acceptance of the [feature brief](FEATURE.md) in [FDOCS-002](https://github.com/pchemguy/SQLiteInfoSchema/issues/222).

## Decisions and applicability

- The request provides the visible field lists, ordering, schema restriction, and `hide_system` predicate for both helpers.
- The brief proposes applying the projection change to the two companion helpers, with the public views retaining their current `name, sql` projections. Direct consumers of the helpers receive a wider row shape.

## Stage evidence

| Stage | Source and evidence |
| --- | --- |
| FDOCS-001 | Verified the published baseline, preparation branch and scope, and tracking projection. Reused the existing [manual provenance directory](../ai-logs/AGENTS.md). |
| FDOCS-002 | [FEATURE.md](FEATURE.md), blob `9d42dff7e3cf225b3245c1046ea883da34c05287`. Checked both projections, ordering, schema selection, filter behavior, and the proposed public-view boundary against the request and baseline. Human acceptance pending. |

## Pending transitions

The preparation context is published and [FDOCS-001](https://github.com/pchemguy/SQLiteInfoSchema/issues/221) is closed. The brief awaits review before architectural assessment or specification.
