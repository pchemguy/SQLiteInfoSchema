# R08 verification

[A-001](REVISION-PLAN.md) is complete on `revision/018_251e564-pytest-autoexts` for return to `main`. The [session fixture](../../../../infoschema/tests/conftest.py) derives the expected registry from the loading mode and the exact SQLite dispatcher option. Checking the option value distinguishes the generated dispatcher from direct registration. The [registry test](../../../../infoschema/tests/test_autoexts.py) compares the expected view with the catalog and checks the entry for Info Schema alongside the supported built-ins. The [README](../../../../README.md#run-the-tests) states the build assumptions.

## Failure checks

Temporary builds exercised the following defects with both schema trust settings. No altered C or generator sources were committed.

- Skipping just the registry creation call on SQLite 3.50.4 previously passed all 133 tests. The revised suite exited 1 with 55 failures and 78 passes. Both registry cases reported `information_schema.autoexts expected=True, present=False`. The remaining failures came from the shared view counts and name checks.
- Omitting only the generated `infoschema` entry previously passed all three registry tests. Both SQL cases now fail on the missing row while the generator test passes.
- A standalone loadable with a deliberately supplied registry failed both SQL cases with `expected=False, present=True`.

## Passing checks

- All eight Linux combinations of bundled or loadable, automatic or manual-only activation, and environment access on or off passed. Four enabled runs passed 133 tests each. Four disabled runs passed 130 each with three expected skips each.
- A core registered directly through `sqlite3InfoschemaInit` passed all 133 tests without the registry. The full, project-only and Info Schema-only GCC builds each passed 130 tests with three expected skips.
- Four supplemental checks passed for the README and demo. The revision leaves runtime behavior, build scripts and v0.6.0 unchanged. Windows and macOS were outside this Linux verification.
