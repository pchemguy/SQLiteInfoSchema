# SQLite binary path contract

1. A nonzero SQLITE_ENABLE_ENVIRON enables the function and measurement. Zero or omission removes both, including loader dependencies. Preserve all existing view names and columns.
2. Register infoschema_sqlite_path() at initialization even when startup activation is disabled. Accept exactly zero arguments and mark it SQLITE_INNOCUOUS. Calls work in stored views with either trust setting, before manual activation and after DETACH.
3. Return the loader-reported path of the SQLite engine serving this connection as UTF-8 TEXT. Keep its spelling, including relative names. A separate extension file must not identify itself. Loading a second SQLite image must not change the first association.
4. For an unsupported loader, missing or empty path, failed lookup or incomplete conversion return SQL NULL. Preserve the rest of stats. Allocation failures report an SQLite error.
5. Emit exactly one sqlite_path row second in a direct stats scan, between sqlite_version and source_id, with the same value as the scalar. Verify both the helper and public view under default and custom names. Keep the other rows in reference order and compute live counts from the same connection.

The [component interfaces](FEATURE_DECOMPOSITION.md) cover both build paths. Existing activation, error cleanup and environment formatting remain in force.
