# SQLite Info Schema v0.23.0

- `tables_columns` and `views_columns` list the columns of tables and views in `main`. Each row starts with the owning relation name and includes the seven native `table_xinfo` fields.
- The corresponding `"~tables_columns"(schema)` and `"~views_columns"(schema)` helpers support attached databases and follow the owning companion's live `hide_system` setting.
- The individual `"~table_xinfo"` helper defaults to `main.sqlite_schema`. Omitted, NULL, and blank inputs use the corresponding default. The first positional argument selects the schema.

## Package and verification

The release contains `infoschema.c` and `infoschema.c.sha256`. All 221 tests passed from both pytest roots using Linux GCC builds with startup activation enabled and compiled out. Native Windows verification was unavailable.
