# SQLite Info Schema feature handoff

The [feature brief](FEATURE.md) proposes `isa`, a connection-local DIRECTONLY function that attaches an in-memory information schema and creates its first companion view over `main_sqlite_schema`. New connections activate it by default. The compile definition `SQLITE_OMIT_INFOSCHEMA_AUTOACTIVATE` and the process environment variable `OMIT_INFOSCHEMA_AUTOACTIVATE` control automatic activation.

Campaign `004_3359bce` is open on `design-docs/004_3359bce-information-schema-activation`. The [preparation record](FEATURE_PREPARATION.md), [checklist](FEATURE_DOCS_TASKS.md) and [milestone 23](https://github.com/pchemguy/SQLiteInfoSchema/milestone/23) track the work. [Brief review #76](https://github.com/pchemguy/SQLiteInfoSchema/issues/76) is the next checkpoint.
