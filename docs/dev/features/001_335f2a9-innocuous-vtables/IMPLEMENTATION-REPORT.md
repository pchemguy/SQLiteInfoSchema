# Stored-schema reflection implementation report

Phase 5 delivers the `SQLITE_VTAB_INNOCUOUS` option in the single constructor shared by all eleven public reflection tables. The current module operates on the supplied SQLite connection. Engine metadata, database settings and attachments, and main-catalog metadata retain their existing SQL contracts. A manually attached in-memory `info_schema` provides a tested location for companion views over those tables.

The [phase report](PHASE-REPORT.md) records the Linux and Windows results, error injection and package verification. The [active project task list](../../TASKS.md#phase-5--stored-schema-reflection) owns T-029 through T-031. The release tag is `v0.5.0` and the stable asset names are `infoschema.c` and `infoschema.c.sha256`. Configuration applies to the public virtual tables; backing SQL resolves names on the host connection. Automatic attachment and companion-view creation belong to later functionality.
