# Built-in extension names in autoexts

Revision 016 completes [A-001](REVISION-PLAN.md) from [c3a40f8](https://github.com/pchemguy/SQLiteInfoSchema/commit/c3a40f88f3bf613c8946ed6f8651f53a218d0661) on `revision/016_c3a40f8-builtin-autoexts` for return to `main`.

The [generator](../../../../tool/patch_sqlite_misc_autoext.tcl) emits only comma-terminated dispatcher entries. The [embedded header](../../../../src/infoschema.c) combines that fragment with eight guarded built-ins in `IS_AUTOEXT_JSON`. One `json_each` scan supplies the ordered names. DISTINCT suppresses a repeated name. The [build guide](../../../../README.md#bundled-sqlite-core) describes the new fragment format and the need to regenerate older dispatchers.

## Linux verification

- The [generator test](../../../../infoschema/tests/test_autoexts.py) compiled all eight subsets of three test initializers with all eight built-in flags defined. The emitted strings and calls matched the dispatched subset each time. The empty subset emitted an empty string. Incremental regeneration produced identical output.
- SQLite 3.50.4 with all eight built-ins, Info Schema and two test initializers returned exactly 11 names. The stored SQL contained one array with a trailing comma, one json_each call and no UNION.
- Twelve separate loadable builds on SQLite 3.46.1 covered each built-in flag individually, an absent macro, an empty fragment, a dispatcher entry alone and a duplicate ICU name. Default and custom views returned the expected ordered names with schema trust on and off. The absent macro omitted the view.
- Ran the full pytest suite against loadable and bundled builds, each with automatic activation compiled in and out. All four runs with environment access passed 133 tests each. Each of the other four passed 130 and skipped three environment-specific checks.

No change to the activation or attachment routines. Desktop clients, Windows/MSVC and macOS were outside this Linux run.
