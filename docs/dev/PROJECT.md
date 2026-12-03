# SQLite Info Schema Extension

SQLite Info Schema gives developers short, read-only virtual table names for inspecting a database from the SQLite shell or an application. For example, these two queries should return the same function registrations in the same order on a given connection.

```sql
SELECT * FROM pragma_function_list ORDER BY builtin, name, narg;
SELECT * FROM is__functions;
```

The extension uses the connection supplied by SQLite. Its reflection tables expose engine metadata, non-schema database metadata and schema metadata. Applications can reference the public names from their own stored views and triggers, including companion views in an explicitly attached in-memory database.

## Information schema activation

A default build creates the private in-memory `information_schema` on each new connection. Its `main_schema` view reads the main catalog through the fixed companion table `_catalog`. Apps can select an attached schema's catalog with `pragma_schema('aux')` or `information_schema._catalog('aux')`. The same module supports application-created read-only catalog tables. The companion's `modules` view reads the complete native module registry through the local `_modules` instance. The companion's `collations`, `compile_options`, `functions`, `pragmas`, and `databases` views also read local `pragma_schema` instances backed by native PRAGMAs. The four type-specific companion views read local schema-aware helpers for tables, views, indexes, and triggers. The companion stats view uses the local `_stats` helper to read main. Direct helper calls can select another schema for header values, journal mode, and object counts. An application can use the DIRECTONLY `isa()` function to choose an alias and a view-name prefix when creating the companion. Use SQLite's `DETACH DATABASE` to remove the companion. The build define `SQLITE_OMIT_INFOSCHEMA_AUTOACTIVATE` and the process variable `OMIT_INFOSCHEMA_AUTOACTIVATE` control this startup behavior. [SQL contract](SPEC.md#information-schema-activation)

## Build and registration

The extension is built into the custom SQLite amalgamation. Every new connection must be able to query the shortcuts immediately. The build's auto-extension dispatcher calls the existing `sqlite3InfoschemaInit` entry point, which delegates to `infoschemaInit(sqlite3 *db)`. All SQL object registration calls must occur inside `infoschemaInit`. The template for both functions is in [src/infoschema.c](../../src/infoschema.c).

## SQL shortcuts

`is__main_sqlite_schema` registers first under that exact name. All modules use the `is__` prefix. The mixed catalog and the four type-specific listings query `main.sqlite_schema`, also known as `sqlite_master`. The database list and registration inventories describe the querying connection. A plain scan follows the order shown below. Callers can apply their own `WHERE` and `ORDER BY` clauses.

| Shortcut | Result columns | Rows and plain scan order |
| --- | --- | --- |
| `is__main_sqlite_schema` | `rowid`, `type`, `name`, `tbl_name`, `sql` | All main catalog entries, including SQLite-internal entries, ordered by `type`, `tbl_name`, then `name`. The first column is the native catalog rowid. |
| `is__databases` | `seq`, `name`, `file` | One row per database reported by `pragma_database_list`, in its native order. Includes attached databases and the temporary database when present. |
| `is__tables` | `name`, `sql` | Catalog rows of type `table`, excluding names with the reserved `sqlite_` prefix, ordered by `name`. |
| `is__views` | `name`, `sql` | Views ordered by `name`. |
| `is__indexes` | `name`, `tbl_name`, `sql` | Indexes ordered by `tbl_name`, then `name`. Excludes names matching `sqlite_*`. |
| `is__triggers` | `name`, `sql` | Triggers ordered by `name`. |
| `is__functions` | `name`, `builtin`, `type`, `enc`, `narg`, `flags` | Every row from `pragma_function_list`, ordered by `builtin`, `name`, then `narg`. |
| `is__collations` | `seq`, `name` | Registered collations ordered by `seq`. |
| `is__modules` | `name` | Registered virtual table modules whose names do not match `GLOB 'is__*'`, ordered by `name`. |
| `is__pragmas` | `name` | Supported PRAGMA names ordered by `name`. |
| `is__compile_options` | `name`, `value` | Compile options ordered by `name`. Split at the first `=` and retain the remaining text. A flag without `=` has an empty text value. |
| `is__stats` | `name`, `value` | Sixteen measurements in the sequence below. Each value retains the SQLite storage class of the underlying query. |

The underscore in the reserved `sqlite_` prefix is literal. For example, a user table named `sqliteXdemo` appears in `is__tables` and contributes to `tables`. See SQLite's [schema table](https://www.sqlite.org/schematab.html) and [PRAGMA reference](https://www.sqlite.org/pragma.html).

## Statistics

| Measurements in scan order | What they report |
| --- | --- |
| `sqlite_version`, `source_id` | SQLite version and source identifier. |
| `schema_version`, `application_id`, `user_version`, `journal_mode` | Current settings of the main database. |
| `databases`, `functions_distinct`, `collations`, `modules`, `pragmas` | Counts from the matching connection inventory shortcuts. The module count inherits the `is__modules` filter. `functions_distinct` counts distinct function names, so multiple arities contribute once. |
| `compile_options` | Number of rows in `is__compile_options`. |
| `tables`, `views`, `indexes`, `triggers` | Main-schema object counts from the corresponding shortcuts. |
