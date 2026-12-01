# SQLite Info Schema handoff

Phase 6 delivers the eleven prefixed virtual tables and the v0.5.0-to-v0.6.0 migration. The [project specification](SPEC.md), [native SQL reference](spec/shortcuts.md) and [main task list](TASKS.md#phase-6--prefixed-sql-names) own the current behavior. The [campaign archive](features/002_c0633ee-is-vtable-prefix/README.md) contains the approved preparation package and its reviews.

The GCC/Conda and native Windows MSVC builds each passed 74 tests from both pytest roots. A database created by the released v0.5.0 build was reopened and migrated under both trust settings. The [phase report](features/002_c0633ee-is-vtable-prefix/PHASE-REPORT.md) records the environments, release checksum and verification evidence. [Release v0.6.0](https://github.com/pchemguy/SQLiteInfoSchema/releases/tag/v0.6.0) · [Release notes](../../RELEASE-NOTES.md)

All three Phase 6 task issues and both milestones closed after their results were published. The [delivery milestone](https://github.com/pchemguy/SQLiteInfoSchema/milestone/18) and the [phase review milestone](https://github.com/pchemguy/SQLiteInfoSchema/milestone/19) retain the tracking history.
