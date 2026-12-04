# SQLite Info Schema Extension

SQLite Info Schema gives developers read-only companion views and virtual tables for inspecting a database from the SQLite shell or an application. For example, these two queries should return the same function registrations in the same order on a given connection.

```sql
SELECT * FROM pragma_function_list ORDER BY builtin, name, narg;
SELECT isa();
SELECT * FROM information_schema.functions;
```

The extension uses the connection supplied by SQLite. Its reflection tables expose engine metadata, non-schema database metadata and schema metadata. Persistent views and triggers can use named `pragma_schema` instances in their own schema.

## Information schema activation

A default build creates the private in-memory `information_schema` on each new connection. Its `main_schema` view reads the main catalog through the fixed companion table `_catalog`. Apps can select an attached schema's catalog with `pragma_schema('aux')` or `information_schema._catalog('aux')`. The same module supports application-created read-only catalog tables. The companion's `modules` view reads the complete native module registry through the local `_modules` instance. The companion's `collations`, `compile_options`, `functions`, `pragmas`, and `databases` views also read local `pragma_schema` instances backed by native PRAGMAs. The four type-specific companion views read local schema-aware helpers for tables, views, indexes, and triggers. The companion stats view uses the local `_stats` helper to read main. Direct helper calls can select another schema for header values, journal mode, and object counts. An application can use the DIRECTONLY `isa()` function to choose an alias and a view-name prefix when creating the companion. Use SQLite's `DETACH DATABASE` to remove the companion. The build define `SQLITE_OMIT_INFOSCHEMA_AUTOACTIVATE` and the process variable `OMIT_INFOSCHEMA_AUTOACTIVATE` control this startup behavior. [SQL contract](SPEC.md#information-schema-activation)

## Build and registration

The extension is built into the custom SQLite amalgamation. Every new connection can use `pragma_schema` and call `isa()`. The build's auto-extension dispatcher calls the existing `sqlite3InfoschemaInit` entry point, which delegates to `infoschemaInit(sqlite3 *db)`. All SQL object registration calls must occur inside `infoschemaInit`. The template for both functions is in [src/infoschema.c](../../src/infoschema.c).

## Companion views

The names below are qualified by the companion alias, which defaults to `information_schema`. The mixed catalog and the four type-specific listings query `main.sqlite_schema`, also known as `sqlite_master`. The database list and registration inventories describe the querying connection. A plain scan follows the order shown below. Callers can apply their own `WHERE` and `ORDER BY` clauses.

| View | Result columns | Rows and plain scan order |
| --- | --- | --- |
| `main_schema` | `rowid`, `type`, `name`, `tbl_name`, `sql` | All main catalog entries, including SQLite-internal entries, ordered by `type`, `tbl_name`, then `name`. The first column is the native catalog rowid. |
| `databases` | `seq`, `name`, `file` | One row per database reported by `pragma_database_list`, in its native order. Includes attached databases and the temporary database when present. |
| `tables` | `name`, `sql` | Catalog rows of type `table`, excluding names with the reserved `sqlite_` prefix, ordered by `name`. |
| `views` | `name`, `sql` | Views ordered by `name`. |
| `indexes` | `name`, `tbl_name`, `sql` | Indexes ordered by `tbl_name`, then `name`. Excludes names matching `sqlite_*`. |
| `triggers` | `name`, `sql` | Triggers ordered by `name`. |
| `functions` | `name`, `builtin`, `type`, `enc`, `narg`, `flags` | Every row from `pragma_function_list`, ordered by `builtin`, `name`, then `narg`. |
| `collations` | `seq`, `name` | Registered collations ordered by `seq`. |
| `modules` | `name` | Every registered virtual table module, ordered by `name`. |
| `pragmas` | `name` | Supported PRAGMA names ordered by `name`. |
| `compile_options` | `name`, `value` | Compile options ordered by `name`. Split at the first `=` and retain the remaining text. A flag without `=` has an empty text value. |
| `stats` | `name`, `value` | Sixteen measurements in the sequence below. Each value retains the SQLite storage class of the underlying query. |

The underscore in the reserved `sqlite_` prefix is literal. For example, a user table named `sqliteXdemo` appears in `tables` and contributes to `tables`. See SQLite's [schema table](https://www.sqlite.org/schematab.html) and [PRAGMA reference](https://www.sqlite.org/pragma.html).

## Statistics

| Measurements in scan order | What they report |
| --- | --- |
| `sqlite_version`, `source_id` | SQLite version and source identifier. |
| `schema_version`, `application_id`, `user_version`, `journal_mode` | Current settings of the selected database, which defaults to `main`. |
| `databases`, `functions_distinct`, `collations`, `modules`, `pragmas` | Counts from native connection PRAGMAs. The module count includes every registered module. `functions_distinct` counts distinct function names, so multiple arities contribute once. |
| `compile_options` | Number of rows in native `PRAGMA compile_options`. |
| `tables`, `views`, `indexes`, `triggers` | Object counts in the selected schema using the same catalog predicates as the typed listings. |
