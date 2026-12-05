# Revision 033 verification

## V-001 — Rename the hidden schema column

The full and typed catalogs and stats declare `schema TEXT HIDDEN`. The architecture describes the same positional argument as `schema`. Updated the SQL examples, the migration note, and the tests that inspect and query the column.

The rebuilt SQLite 3.55.0 runtimes passed all 84 focused catalog, stats, and consumer surface tests in both Linux startup configurations. The suite checks the declaration and hidden flag, equality-based schema selection, direct projection, joins, positional arguments, and the visible `SELECT *` results.

## V-002 — Regression and stored SQL verification

The GCC bare builds used the same SQLite 3.55.0 source as the baseline, with source ID `2026-12-05 01:22:47 504dde79e1d56638d99b3970a0f91ce224ab8d1968f70729b62730e9bc273a1b`. Ran `/usr/bin/python3 -m pytest -q -p no:cacheprovider --tb=short` with each matching library and startup policy.

| Linux build | Repository root | `infoschema/` |
| --- | --- | --- |
| Startup activation enabled | 201 passed | 201 passed |
| Startup activation compiled out | 201 passed | 201 passed |

Under each trust setting, saved a view and trigger that selected `schema_name` from a named virtual table with the baseline build. Both consumers reported `no such column: schema_name` with the revised build. Recreated the view and trigger with `schema`. Both then returned the expected schema and table name with the original virtual table declaration and application data.

The old identifier appears in current usage documentation only because it is needed for migration. Earlier campaign records and released files retain their historical wording. Native Windows execution was unavailable. The revision passed the available checks for integration into `main`.
