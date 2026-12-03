SQLite Info Schema v0.14.0 migrates the companion `collations`, `compile_options`, `functions`, and `pragmas` views to local read-only instances of `pragma_schema`.

Each instance reads its native PRAGMA without registering a table-valued PRAGMA wrapper. The views work with `trusted_schema` either `ON` or `OFF`, retain their established columns and order, and honor the configured companion alias and view prefix. Compile options still split at the first equals sign.

The release includes `infoschema.c` and `infoschema.c.sha256`.
