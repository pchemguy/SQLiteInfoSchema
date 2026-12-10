# Include built-in extensions in autoexts

Revision `016_c3a40f8` starts on `revision/016_c3a40f8-builtin-autoexts` from [main, c3a40f88f3bf613c8946ed6f8651f53a218d0661](https://github.com/pchemguy/SQLiteInfoSchema/commit/c3a40f88f3bf613c8946ed6f8651f53a218d0661) and returns to `main`.

## A-001 — Extend and simplify the generated list

Add FTS3, FTS5, ICU, RTREE, DBPAGE_VTAB, DBSTAT_VTAB, STMTVTAB and BYTECODE_VTAB to the [registry generator](../../../../tool/patch_sqlite_misc_autoext.tcl) under the corresponding SQLITE_ENABLE guards. Keep the existing lowercase naming convention and dispatcher calls. Emit a trailing comma for each selected name and remove the first-entry flag. SQLite's json_each reads the resulting JSON5 array directly.

Update the [registry tests](../../../../infoschema/tests/test_autoexts.py) and existing documentation. Check individual guards, combinations, duplicate suppression, incremental regeneration, empty output, and the public view in bundled builds. Verify the ordinary loadable build remains unaffected.
