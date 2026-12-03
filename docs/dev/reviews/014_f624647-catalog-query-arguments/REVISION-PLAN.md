# Revision plan for catalog query arguments

## Campaign and scope

- Campaign `014_f624647` starts from `f62464749404e658556bd36de16342d582874ec5` on `main`.
- Working branch `revision/014_f624647-catalog-query-arguments` has `main` as its creation parent and integration target.
- The user requested a revision to support `information_schema._catalog('aux')` through the existing `pragma_schema` module.
- The maintainer directed implementation after review of [the published specification](https://github.com/pchemguy/SQLiteInfoSchema/commit/616ad02011bc20a0d4a3b1f9640dcd5e0f043552). The accepted preparation was integrated into `main` at `6e260b1cb76addca7dd9a00caf11d7ced75e4ae6`.

## Current behavior and target

The [current specification](../../SPEC.md) selects the catalog source through a named table's creation arguments. Activation already creates `_catalog USING pragma_schema`. Keep that activation path and allow a query to select the source through a hidden `schema_name` column. The same module also exposes the unprefixed eponymous query.

```sql
SELECT * FROM information_schema._catalog('aux');
SELECT * FROM pragma_schema('aux');
```

With the eponymous form and the companion's default instance, an omitted argument, SQL `NULL`, or a blank string selects `main`. A named instance created with an explicit schema keeps its existing default when the query omits the argument. An explicit query argument selects the source for that scan. Keep the existing five visible columns and catalog rowids.

## Governing documents

Update [SPEC.md](../../SPEC.md) to define query arguments and their precedence over creation defaults. Align the current [project brief](../../PROJECT.md), [architecture](../../ARCHITECTURE.md), and [decomposition](../../DECOMPOSITION.md) where they describe the catalog API or callback responsibilities. Present the applicable document proposals for human review before dependent source changes.

## Ordered revisions

| Action | Outcome | Recheck |
| --- | --- | --- |
| V-001 | Establish the query argument contract and default precedence. | Review the current specification and applicable design updates against both SQL forms and the existing named-table syntax. |
| V-002 | Enable eponymous and named-instance use of the existing module. Use a hidden input constraint to choose the catalog per cursor. Keep activation and the companion main view on their existing named instance. | Compare both forms with the corresponding `sqlite_schema` query for `main` and an attached schema. Exercise bound parameters, omitted and blank inputs, SQL `NULL`, a quoted schema name, an unavailable schema, and two interleaved cursors targeting different schemas. |
| V-003 | Document both forms in the README and run the relevant pytest checks against custom SQLite. | Verify named creation defaults, unchanged visible output and rowids, one `pragma_schema` module registration, eponymous access with automatic activation disabled, and continued companion-view access under both trust settings. |

## Opening checkpoint

The revision plan and handoff are the opening deliverables. Implementation follows the governing document review and any required GitHub phase activation. The revision report is created when there is implementation and verification evidence to record.

## Execution scope

The published Phase 10 implementation is the baseline. This standalone revision has no new delivery phase or task-list range to activate. GitHub tracking remains enabled for eligible phases.
