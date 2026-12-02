InfoSchema v0.9.1 exposes the complete main catalog through `main_sqlite_schema` and the companion `main_schema` view. SQLite-internal entries such as automatic indexes and `sqlite_sequence` are now visible. The mixed catalog keeps its native rowids and sort order. The separate `is__tables` listing and table count still exclude SQLite-internal table names.

The compile-options inventory uses the `iif` projection over `pragma_compile_options`. The two columns remain `name` and `value`, in name order. Options without an equals sign have an empty value, and an option value can contain additional equals signs.

The release contains `infoschema.c` and its SHA-256 checksum. Use the tag's source archive for the matching tests and documentation.
