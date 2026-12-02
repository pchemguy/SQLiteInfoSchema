# SQLite Info Schema handoff

Revision `005_1b3dda6` repairs InfoSchema startup and manual activation on native read-only connections. The [revision report](reviews/005_1b3dda6-readonly-activation/REVISION-REPORT.md) records the baseline failure, working Linux and Windows results, and remaining client verification limits.

The [SQL contract](SPEC.md#information-schema-activation) and [usage guide](../../README.md#activate-the-information-schema) describe the public feature. The [release notes](../../RELEASE-NOTES.md) describe v0.8.1.
