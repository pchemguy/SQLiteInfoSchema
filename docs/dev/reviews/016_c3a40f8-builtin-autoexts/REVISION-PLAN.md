# Include built-in extensions in autoexts

Revision `016_c3a40f8` starts on `revision/016_c3a40f8-builtin-autoexts` from [main, c3a40f88f3bf613c8946ed6f8651f53a218d0661](https://github.com/pchemguy/SQLiteInfoSchema/commit/c3a40f88f3bf613c8946ed6f8651f53a218d0661) and returns to `main`.

## A-001 — Extend the view and simplify the generated list

The maintainer clarified the split between the two files. The [registry generator](../../../../tool/patch_sqlite_misc_autoext.tcl) emits comma-terminated entries for the dispatcher alone, without surrounding brackets or a first-entry flag. Keep the existing dispatcher calls.

In the [embedded header](../../../../src/infoschema.c), extend that macro with entries for FTS3, FTS5, ICU, RTREE, DBPAGE_VTAB, DBSTAT_VTAB, STMTVTAB and BYTECODE_VTAB under their respective SQLITE_ENABLE guards. Preserve lowercase naming and supply both array brackets here. Use one json_each call and no UNION.

Update the [registry tests](../../../../infoschema/tests/test_autoexts.py) and existing documentation. Check individual guards, combinations, duplicate suppression, incremental regeneration, empty output, and the public view in bundled builds. Verify the ordinary loadable build remains unaffected.
