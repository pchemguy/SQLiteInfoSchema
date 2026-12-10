# Autoextension registry

Revision `015_7176345` starts from [main, 71763459ffca1edb3c9274bc52b126b8ac91a174](https://github.com/pchemguy/SQLiteInfoSchema/commit/71763459ffca1edb3c9274bc52b126b8ac91a174) on `revision/015_7176345-autoextension-registry` and targets `main`.

The maintainer requested a compile-time registry from the dispatcher and a public SQL view. The [build order change](https://github.com/pchemguy/SQLiteInfoSchema/commit/c84c13fbb4f92e55e134b74e441d54c7621a0d63) places the dispatcher before project extensions even in a build without stock extras.

## A-001 — Expose the configured autoextensions

1. Extend [generate_dispatcher](../../../../tool/patch_sqlite_misc_autoext.tcl) to emit `SQLITE_AUTOEXT_LIST` in `misc_ext_init.c`. Use the existing ordered registry and the same definedness checks as the calls. Generate valid JSON for any subset, including an empty array. Keep incremental runs deterministic.
2. In the [embedded header](../../../../src/infoschema.c), guard the complete `autoexts` view with `SQLITE_AUTOEXT_LIST`. Select `value AS name` from `json_each` in name order. Apply the usual attachment and suffix rules. The view requires no new helper or runtime tracking.
3. Verify generated C and JSON, build order, both trust settings, view and helper counts, custom names, reactivation, and builds without the macro. Exercise the desktop activation checks. Align the tests, public guide and existing project references with the requested behavior.

Scope covers this repository's generator and consumer. A row identifies an initializer selected at compilation. The view makes no claim about runtime load events or successful execution of individual initializers.
