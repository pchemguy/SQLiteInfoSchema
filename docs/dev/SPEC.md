# Behavior contract

1. **SQL surface.** Return the columns, values, predicates and specified ordering of the 18 queries in [PROJECT](PROJECT.md). Preserve SQLite storage classes and NULLs. A new scan reflects the connection's current state. Independently opened cursors can be interleaved. Propagate prepare and step errors through SQLite.
2. **Activation.** Make the private information schema available by default. Suppress startup activation when compiled with SQLITE_OMIT_INFOSCHEMA_AUTOACTIVATE or when the environment variable SQLITE_OMIT_INFOSCHEMA_AUTOACTIVATE has a nonempty value other than the exact string `0`. When automatic activation runs, read SQLITE_INFOSCHEMA_NAME and SQLITE_INFOSCHEMA_SUFFIX independently, using the same validation and empty-value defaults as the two isa arguments. Invalid values fail initialization. Suppressing automatic activation bypasses these settings. Manual activation remains available and does not consult the environment for names. A successful isa call returns NULL.
3. **Names.** Default omitted, NULL and empty arguments independently to information_schema and the empty suffix. Accept ASCII schema names matching [A-Za-z_][A-Za-z0-9_]{0,17} and suffixes matching [A-Za-z0-9_]{0,6}. Reject SQLite keywords as custom schema names, ignoring case. Reject nontext non-NULL input, embedded NULs and invalid names with a SQL error on fresh activation. Pad the schema slot on the left to 18 bytes and suffix slot on the right to six. Keep padding outside unquoted identifiers.
4. **Connection state.** While the remembered name is attached, subsequent valid-arity isa calls succeed without examining the new arguments. After DETACH resolve arguments afresh. An occupied new target produces an error and preserves the caller's database. Failed activation leaves the connection usable for retry. Read-only main databases are supported. In the amalgamated core, fresh activation inside a caller transaction or savepoint preserves the caller’s pending work and keeps all activated views usable after rollback. Builds limited to the public API require autocommit for fresh activation. The already-active no-op also works inside transactions.
5. **Registration.** Use fixed infoschema_* eponymous-only helpers. Query public views with trusted_schema=OFF. Restrict isa to direct calls. Support the repository's loadable and core initialization entry points.
6. **Verification.** Compare the 18 SQL-backed views and their direct helpers to the canonical SELECT statements on the same connection. Exercise custom naming, defaulting, invalid names, two successive activations, concurrent cursors, changed registrations, a populated main schema, trusted_schema modes and suppressed startup. Copy the baseline test schema into tests when writing the first test that uses it.

7. **Dependent inventories.** Resolve companion view names per connection after successful activation. Preserve the reference SQL joins, object filters, NULLs, hidden labels, and JSON array ordering. Only the two `_nosqlite` variants filter names matching `sqlite_*`. Both column inventories leave row order unspecified.

## Autoextension registry

When `SQLITE_AUTOEXT_LIST` is defined, create `<schema>.autoexts<suffix>` with one `name` column. Read the combined JSON5 array with `json_each` and order by name. An empty array gives zero rows. Omit the view if the macro is absent. Register no additional helper.

`SQLITE_AUTOEXT_LIST` supplies comma-terminated JSON strings for selected dispatcher guards without array brackets. `infoschema.c` appends entries for the defined `SQLITE_ENABLE_*` guards for FTS3, FTS5, ICU, RTREE, DBPAGE_VTAB, DBSTAT_VTAB, STMTVTAB and BYTECODE_VTAB and supplies the brackets. Return each lowercase guard suffix once. A guard defined as zero counts as defined. Runtime loading and subsequent connection activity leave the list unchanged.

## Process environment

A nonzero `SQLITE_ENABLE_ENVIRON` adds the read-only, innocuous `infoschema_environ` module and `<schema>.environ<suffix>`. An undefined or zero switch omits both and their enumeration dependencies. Automatic activation is independent. Both columns, `name` and `value`, return TEXT. A fresh scan copies the current environment with independent one-based row IDs. Preserve equals signs within values and the initial equals sign of a Windows drive name. Propagate capture and size errors without disclosing variable contents.

Keep scalar values intact. Split on every native path separator (semicolon on Windows, colon elsewhere). Emit a JSON array even when zero or one field survives. Discard blank fields, reuse paired outer quotes, escape inner quotes once, and encode backslashes and control characters. Preserve order and duplicates. Replace malformed UTF-8 in lists. [Examples](features/009_3f2b71b-environ/FEATURE.md#value-formatting) · [SQL checks](../../infoschema/tests/test_environ.py)

## SQLite binary path

A nonzero `SQLITE_ENABLE_ENVIRON` registers the innocuous zero-argument `infoschema_sqlite_path()` on successful initialization, including manual-only connections. Stored SQL can call it with either schema trust setting. It remains available after `DETACH`. A direct scan of `infoschema_stats` or its public view emits `sqlite_path` once between `sqlite_version` and `source_id`. With the switch undefined or zero, omit the scalar, measurement and lookup dependencies.

Return the loader's spelling of the current engine image as a single UTF-8 TEXT value, preserving relative names. Return SQL NULL for an unsupported or failed lookup, empty name, truncation or failed conversion. Report allocation failure as an error. Compare the additional row independently and preserve all other reference measurements, including live registration counts. [SQL checks](../../infoschema/tests/test_sqlite_path.py)

[Source queries](../ai-logs/reflection/info_schema_fixed_sqlite.sql) · [Decisions](EXPLORATORY_NOTES.md)
