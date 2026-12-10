# Pytest compatibility with manual-only builds

Revision `013_57cce56` starts from [main, 57cce5668a76bdc2e11839831b4507aed4e49a00](https://github.com/pchemguy/SQLiteInfoSchema/commit/57cce5668a76bdc2e11839831b4507aed4e49a00) on `revision/013_57cce56-pytest-activation` and returns to `main`. The maintainer requested a dedicated test revision after the [GCC hook fix](https://github.com/pchemguy/SQLite-ICU-MinGW/pull/38). The [activation and feature contracts](../../SPEC.md) already cover these builds. Keep the C implementation and build settings unchanged.

## A-001 — Exercise both startup modes

Address the test limitations identified in R03 and R09 of the README review. The original enabled manual-only loadable run had 68 failures, 49 passes and 3 skips. The suite expected a startup attachment and inferred optional functionality from an unactivated connection.

- Separate raw startup observation from connections ready for inventory queries. Probe automatic activation once with clean settings, allow an explicit build expectation and preserve deliberate manual activation.
- Exercise startup switches, naming, invalid settings, collisions and retry in both modes. Verify optional registration after explicit activation and reject an explicit path expectation on a disabled build.
- Update the [test instructions](../../../../README.md#run-the-tests) and check all eight Linux combinations of loadable or bundled SQLite, automatic or manual-only activation, and optional features enabled or disabled. Check wrong expectations, inherited startup settings and the unavailable-path case.

Record results and limitations in REVISION-REPORT.md alongside the test changes. Verify the complete revision before integration. No new implementation phase or release is planned.
