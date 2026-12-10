# Require the autoexts view in dispatcher builds

Revision `018_251e564` starts at [main, v0.6.0](https://github.com/pchemguy/SQLiteInfoSchema/commit/251e564002574dc39097aa5c1955ed11efbde398) on `revision/018_251e564-pytest-autoexts` and returns to `main`. The maintainer accepted the R08 follow-up for pytest and its [guide](../../../../README.md#run-the-tests). The [registry contract](../../SPEC.md#autoextension-registry), implementation, generator, build harnesses and release remain unchanged.

## A-001 — Derive registry expectations independently

The 0.6.0 suite passed all 133 cases on a bundled SQLite 3.50.4 build with the generated dispatcher but with registry view creation deliberately omitted. The fixture used the observed schema to decide what to require.

Use the Python connection's loading mode and SQLite's reported dispatcher identity to derive expectations for the supported harnesses. Check the public view and its contents under both trust settings. Keep standard standalone loads and directly registered cores without the generated list working. Document the inference and its limits.

Recheck the same broken build, a registry with missing entries, standard loadable and bundled variants, manual activation, and builds with and without environment access. Record outcomes in REVISION-REPORT.md and integrate the verified revision.
