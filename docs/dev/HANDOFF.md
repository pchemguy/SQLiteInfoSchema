# SQLite Info Schema handoff

Phase 8 delivers `isa()` and the connection’s default `information_schema.main_schema` view. The [SQL contract](SPEC.md#information-schema-activation), [main task list](TASKS.md#phase-8--information-schema-activation), and [campaign archive](features/004_3359bce-information-schema-activation/README.md) own current behavior and evidence.

The default and compile-omitted builds passed 95 tests at both pytest roots on Linux GCC and native Windows x64 MSVC. Without a root README, the tested layouts passed 94 with only its example skipped. The [phase report](features/004_3359bce-information-schema-activation/PHASE-REPORT.md) records the source ID, mapped libraries and checksum. [Release notes](../../RELEASE-NOTES.md)

All three product issues and both Phase 8 milestones closed after their results were published. [Delivery milestone](https://github.com/pchemguy/SQLiteInfoSchema/milestone/24) · [Phase review milestone](https://github.com/pchemguy/SQLiteInfoSchema/milestone/25) · [v0.8.0 release](https://github.com/pchemguy/SQLiteInfoSchema/releases/tag/v0.8.0)
