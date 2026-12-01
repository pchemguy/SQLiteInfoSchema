# SQLite Info Schema handoff

Phase 7 adds the first-registered `main_sqlite_schema` table. Its public `rowid` is the rowid in the main catalog. The [SQL contract](SPEC.md), [native reference query](spec/shortcuts.md#main_sqlite_schema) and [main task list](TASKS.md#phase-7--main-schema-catalog) own the current behavior. The [campaign archive](features/003_47cded7-main-sqlite-schema/README.md) contains the approved preparation package and its reviews.

The custom Linux GCC and native Windows MSVC builds both passed 81 tests from each pytest root. Without a root README, each passed 80 tests with only the README example skipped. The [phase report](features/003_47cded7-main-sqlite-schema/PHASE-REPORT.md) records the tested revisions, loaders and source assets. [Release v0.7.0](https://github.com/pchemguy/SQLiteInfoSchema/releases/tag/v0.7.0) · [Release notes](../../RELEASE-NOTES.md)

All three product issues and both Phase 7 milestones closed after their results were published. The [delivery milestone](https://github.com/pchemguy/SQLiteInfoSchema/milestone/21) and the [phase review milestone](https://github.com/pchemguy/SQLiteInfoSchema/milestone/22) retain the tracking history.
