# SQLite Info Schema Extension

SQLite Info Schema gives developers short, read-only virtual table names for inspecting a database from the SQLite shell or an application. For example, these two queries should return the same function registrations in the same order on a given connection.

```sql
SELECT * FROM pragma_function_list ORDER BY builtin, name, narg;
SELECT * FROM is_funcs;
```

The extension uses the connection supplied by SQLite. Its reflection tables expose engine metadata, non-schema database metadata and schema metadata. Applications can reference the public names from their own stored views and triggers, including companion views in an explicitly attached in-memory database.

## Information schema activation

A default build creates `information_schema.main_schema` on each new connection. The attached in-memory view exposes the main catalog through `main_sqlite_schema`. An application can use the DIRECTONLY `isa()` function to choose an alias and a view-name prefix, or to detach the owned schema and reset its options. The build define `SQLITE_OMIT_INFOSCHEMA_AUTOACTIVATE` and the process variable `OMIT_INFOSCHEMA_AUTOACTIVATE` control this startup behavior. [SQL contract](SPEC.md#information-schema-activation)

## Build and registration

The extension is built into the custom SQLite amalgamation. Every new connection must be able to query the shortcuts immediately. The build's auto-extension dispatcher calls the existing `sqlite3InfoschemaInit` entry point, which delegates to `infoschemaInit(sqlite3 *db)`. All SQL object registration calls must occur inside `infoschemaInit`. The template for both functions is in [src/infoschema.c](../../src/infoschema.c).

## SQL shortcuts

`main_sqlite_schema` registers first under that exact name. The other modules use the `is_` prefix. The mixed catalog and the four type-specific listings query `main.sqlite_schema`, also known as `sqlite_master`. The database list and registration inventories describe the querying connection. A plain scan follows the order shown below. Callers can apply their own `WHERE` and `ORDER BY` clauses.

| Shortcut | Result columns | Rows and plain scan order |
| --- | --- | --- |
| `main_sqlite_schema` | `rowid`, `type`, `name`, `tbl_name`, `sql` | All main catalog entries whose names pass `name NOT GLOB 'sqlite_*'`, ordered by `type`, `tbl_name`, then `name`. The first column is the native catalog rowid. |
| `is_databases` | `seq`, `name`, `file` | One row per database reported by `pragma_database_list`, in its native order. Includes attached databases and the temporary database when present. |
| `is_tables` | `name`, `sql` | Catalog rows of type `table`, excluding names with the reserved `sqlite_` prefix, ordered by `name`. |
| `is_views` | `name`, `sql` | Views ordered by `name`. |
| `is_indexes` | `name`, `tbl_name`, `sql` | Indexes ordered by `tbl_name`, then `name`. Includes SQLite-created indexes that have a catalog row, preserving their `NULL` creation SQL. |
| `is_triggers` | `name`, `sql` | Triggers ordered by `name`. |
| `is_funcs` | `name`, `builtin`, `type`, `enc`, `narg`, `flags` | Every row from `pragma_function_list`, ordered by `builtin`, `name`, then `narg`. |
| `is_colls` | `seq`, `name` | Registered collations ordered by `seq`. |
| `is_mods` | `name` | Registered virtual table modules ordered by `name`. |
| `is_pragmas` | `name` | Supported PRAGMA names ordered by `name`. |
| `is_comps` | `name`, `value` | Compile options ordered by `name`. Split at the first `=` and retain the remaining text. A flag without `=` has an empty text value. |
| `is_stats` | `name`, `value` | Sixteen measurements in the sequence below. Each value retains the SQLite storage class of the underlying query. |

The underscore in the reserved `sqlite_` prefix is literal. For example, a user table named `sqliteXdemo` appears in `is_tables` and contributes to `table_count`. See SQLite's [schema table](https://www.sqlite.org/schematab.html) and [PRAGMA reference](https://www.sqlite.org/pragma.html).

## Statistics

| Measurements in scan order | What they report |
| --- | --- |
| `sqlite_version`, `source_id` | SQLite version and source identifier. |
| `schema_version`, `application_id`, `user_version`, `journal_mode` | Current settings of the main database. |
| `database_count`, `function_count`, `collation_count`, `module_count`, `pragma_count` | Counts from the current connection's reflection queries. `function_count` counts distinct function names, so multiple arities contribute once. |
| `compile_option_count` | Number of rows reported by `pragma_compile_options`. |
| `table_count`, `view_count`, `index_count`, `trigger_count` | Main-schema object counts using the same selection rules as the corresponding shortcuts. |
