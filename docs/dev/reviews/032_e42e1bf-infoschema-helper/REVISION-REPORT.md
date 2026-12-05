# Revision 032 verification

## V-001 — Rename the SQL module

The SQL module is registered as `infoschema_helper`. Generated companion definitions and SQL-facing diagnostic prefixes use the same name as registration. Updated the public SQL examples, migration instructions, current project documents and test consumers. The native SQLite PRAGMA names, including `pragma_schema_version`, are unchanged.

The baseline GCC build from `e42e1bf` passed all 201 tests. After the rename, the activation, consumer surface, and cursor test modules passed all 103 tests in each Linux build. Those checks include registration, companion SQL, persisted views and triggers with both trust settings, native callback and fault checks, and rejection of the retired module in direct SQL and in `CREATE VIRTUAL TABLE`.

## V-002 — Regression and migration verification

Built the baseline and renamed source with the same SQLite 3.55.0 source archive and the GCC bare preset. The revision builds enabled the Info Schema hook, with startup activation enabled in one build and compiled out with `SQLITE_OMIT_INFOSCHEMA_AUTOACTIVATE` in the other. SQLite reported source ID `2026-12-05 01:22:47 504dde79e1d56638d99b3970a0f91ce224ab8d1968f70729b62730e9bc273a1b`.

| Linux build | Repository root | `infoschema/` |
| --- | --- | --- |
| Startup activation enabled | 201 passed | 201 passed |
| Startup activation compiled out | 201 passed | 201 passed |

Ran `/usr/bin/python3 -m pytest -q -p no:cacheprovider --tb=short` with the matching library and startup policy. Native Windows execution was unavailable.

For both trust settings, created a file database with a named virtual table and a saved direct query using the old module. The renamed build reported `no such module: pragma_schema` when querying the old virtual table and when trying to drop it. Dropped the old virtual table with the baseline build and recreated it with its original name and arguments using the new module. The renamed build then read both the dependent and direct views and fired the existing dependent trigger. Ordinary table contents matched the baseline.

Searched the current C code, tests and user and project docs for the retired identifier. The only current references document migration or assert rejection. The diff leaves prior campaign archives and the released files intact. The revision passed the available checks for integration into `main`.
