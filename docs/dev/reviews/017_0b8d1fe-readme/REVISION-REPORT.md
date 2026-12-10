# README revision verification

[A-001](REVISION-PLAN.md) is complete on `revision/017_0b8d1fe-readme` for integration into `main`. All R01–R15 findings were addressed. No change to extension behavior or the test harness.

- R01–R03, R05–R08 — The [reference](../../../../README.md#autoexts-optional) identifies 0.6.0 as the first registry release. The guide separates dispatcher wiring, module and function registration, and view availability. It covers build defaults, stale sources and the limits of automatic test detection.
- R04, R09–R10 — The SQL correction passed two successive loads on fresh databases with foreign keys on and off. Both runs retained 10 collections, 100 pictures and 200 memberships. Integrity checks returned ok and foreign key checks returned no rows. A child rowid alias had a NULL candidate and an integer primary key lookup in the query plan. The demonstration schema requires FTS5.
- R11–R15 — Navigation, introduction, license, source guidance and compatibility notes changed within the original heading hierarchy. The heading comparison and internal link checks passed.

## Linux checks

Rebuilt SQLite 3.50.4 with the generated dispatcher and compiled loadable variants for SQLite 3.46.1. Ran pytest for both startup modes and both environment settings in each route. Four enabled runs passed 133 tests each. Four disabled runs passed 130 each and skipped three environment-dependent tests each. No failures.

A separate check ran all 13 SQL blocks and the Python example from the README on an enabled bundled build. The 20 view names matched the reference, and the registry matched the 11 expected names including the selected built-ins. All four supplemental checks passed. The packaging step follows integration. Windows, macOS and GUI clients were outside this documentation and fixture revision.
