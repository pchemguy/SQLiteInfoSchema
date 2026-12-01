# Prefixed SQL names implementation report

Phase 6 delivers the complete [name map](FEATURE.md) in v0.6.0. All eleven modules register on each connection. Applications can migrate direct queries, stored views, firing triggers and caller-defined companion views. The extension’s production change consists of eleven registration strings in [src/infoschema.c](../../../../src/infoschema.c).

The [active task list](../../TASKS.md#phase-6--prefixed-sql-names) owns T-032 through T-034. The [milestone](6.1.md) and [phase review](PHASE-REPORT.md) document the real file upgrade, Linux and native Windows results, release assets and checksum. All in-scope findings were resolved. The application owns the migration of its stored SQL. [v0.6.0 release](https://github.com/pchemguy/SQLiteInfoSchema/releases/tag/v0.6.0)
