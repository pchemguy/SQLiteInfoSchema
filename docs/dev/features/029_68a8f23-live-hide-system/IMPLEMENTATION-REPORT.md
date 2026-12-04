# Feature 029 implementation report

Feature 029 delivers the third `isa()` argument for live, connection-local system-object visibility. The companion defaults to showing SQLite system tables and indexes. Companion stats count the actual table, view, index, and trigger helpers with `UNION ALL`. Public schema-aware views use `main`, and direct helper arguments retain their schema overrides.

The [delivery review](1.1.md) and [phase review](PHASE-REPORT.md) record code and behavior checks, all 198 tests at both pytest roots for both GCC activation configurations, and package verification. Native Windows execution was outside the verification run.

## TODO

None.
