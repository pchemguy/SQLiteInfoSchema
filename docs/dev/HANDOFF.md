# SQLite Info Schema handoff

Revision `006_2e5ace8` allows `isa()` to restore a missing information schema inside a caller savepoint. The [revision report](reviews/006_2e5ace8-savepoint-activation/REVISION-REPORT.md) records the baseline failure, working Linux and Windows results, and remaining client verification limits.

The [SQL contract](SPEC.md#information-schema-activation) and [usage guide](../../README.md#activate-the-information-schema) describe the public feature. The [release notes](../../RELEASE-NOTES.md) describe v0.8.2.
