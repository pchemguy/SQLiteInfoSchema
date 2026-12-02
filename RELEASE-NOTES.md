v0.8.0 adds the DIRECTONLY `isa()` function. A default build attaches a private in-memory database named `information_schema` on each new connection. Its `main_schema` view exposes the five columns and source rowids of `main_sqlite_schema`. The attachment uses one SQLite attachment slot.

```sql
SELECT * FROM information_schema.main_schema;
```

Applications can use `isa()` to activate explicitly, `isa('metadata', 'app_')` to select an alias and view prefix, and `isa('NULL')` to detach the owned schema and reset its settings. Changes to the attachment require autocommit. The function returns integer zero on success and a SQLite error on failure.

Set `OMIT_INFOSCHEMA_AUTOACTIVATE=1` before opening a connection to skip automatic startup. Use the compiler definition `SQLITE_OMIT_INFOSCHEMA_AUTOACTIVATE` to omit the startup block from a build. Manual activation is available with either setting. A failed automatic activation is a connection-open error. [Activation guide](https://github.com/pchemguy/SQLiteInfoSchema/blob/v0.8.0/README.md#activate-the-information-schema)

Linux GCC and native Windows x64 MSVC each passed 95 tests from both pytest roots with the default and compile-omitted builds. The release includes the tracked source `infoschema.c` and its SHA-256 checksum `infoschema.c.sha256`. [Windows verification](https://github.com/pchemguy/SQLiteInfoSchema/actions/runs/46853640085)
