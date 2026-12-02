# Information schema activation implementation report

Phase 8 delivers `isa()` and `information_schema.main_schema`. An application can configure or reset the attached in-memory schema on its own connection. Automatic startup is the default, with a compile-time omission and a process environment opt-out. The native catalog remains available for direct SQL and provides the view’s five columns. [Usage examples](../../../../README.md#activate-the-information-schema)

The [main task list](../../TASKS.md#phase-8--information-schema-activation) owns T-038 through T-040. The [milestone report](8.1.md) records the SQL and failure-path evidence, and the [phase review](PHASE-REPORT.md) records the Linux and Windows build variants and source verification. All in-scope findings were resolved. [Release v0.8.0](https://github.com/pchemguy/SQLiteInfoSchema/releases/tag/v0.8.0)
