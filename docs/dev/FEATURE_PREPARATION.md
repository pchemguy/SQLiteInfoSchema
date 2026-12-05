# Feature preparation record

## Identity and request

- Campaign `034_d242f29` starts from `d242f29b6b929b210e3e4ddb577e21bfd9e75d1a` on `main`.
- Preparation branch `design-docs/034_d242f29-table-view-metadata` targets `main`. The intended implementation branch is `feature/034_d242f29-table-view-metadata`, from the published preparation baseline.
- The maintainer requested extending the companion `"~tables"` and `"~views"` helpers with two SQL projections that join `pragma_table_list` to the selected schema's catalog. The projections supply object metadata, preserve catalog SQL text, read the owning companion's `hide_system`, and order tables by type and name and views by name.
- Baseline owners are the [architecture](ARCHITECTURE.md), [decomposition](DECOMPOSITION.md), [specification](SPEC.md), [plan](PLAN.md), and [tasks](TASKS.md). The [documentation checklist](FEATURE_DOCS_TASKS.md) owns preparation checkoffs.

## Current control

- Interactive single-pass preparation covers companion table and view metadata. Delivery uses strict scope.
- Tracking is enabled. Verified [milestone 57 and all nine stage issues](https://github.com/pchemguy/SQLiteInfoSchema/milestone/57), including each issue's campaign and task markers and milestone association, before branch setup.
- The next document checkpoint is review of the feature brief in [FDOCS-002](https://github.com/pchemguy/SQLiteInfoSchema/issues/222).

## Decisions and applicability

- The request provides the visible field lists, ordering, schema restriction, and `hide_system` predicate for both helpers.
- The brief will propose applying the projection change to the two companion helpers, with the public views retaining their current `name, sql` projections. Direct consumers of the helpers receive a wider row shape.

## Stage evidence

| Stage | Source and evidence |
| --- | --- |
| FDOCS-001 | Verified the published baseline, preparation branch and scope, and tracking projection. Reused the existing [manual provenance directory](../ai-logs/AGENTS.md). |
| FDOCS-002 | First proposal pending. |

## Pending transitions

Verify publication of the preparation context and close [FDOCS-001](https://github.com/pchemguy/SQLiteInfoSchema/issues/221). Publish the feature brief for review before dependent design work.
