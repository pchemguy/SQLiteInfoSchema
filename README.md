---
projects:
  - https://chatgpt.com/g/g-p-6a60b416edf081918615b69ac96e4304
  - https://chatgpt.com/g/g-p-6a660e31e55c8191805f7e5893694e70
urls:
---

# SQLite Info Schema Extension

The custom SQLite build registers read-only virtual tables on every connection. They expose function and module registrations, database settings, and main-schema objects through short names such as `is__functions`, `is__stats`, and `is__tables`.

Development uses [SDD Manager](SDD-MANAGER.md). See the [AI-assisted development disclosure](AI_DISCLOSURE.md).

## Upgrade virtual table names

From v0.9.0, update direct SQL and recreate stored views and triggers that use these v0.8.2 names. From v0.9.2, use `is__main_sqlite_schema` in place of `main_sqlite_schema` in direct SQL and stored views and triggers.

| v0.8.2 | v0.9.0 |
| --- | --- |
| `is_databases` | `is__databases` |
| `is_tables` | `is__tables` |
| `is_views` | `is__views` |
| `is_indexes` | `is__indexes` |
| `is_triggers` | `is__triggers` |
| `is_funcs` | `is__functions` |
| `is_colls` | `is__collations` |
| `is_mods` | `is__modules` |
| `is_pragmas` | `is__pragmas` |
| `is_comps` | `is__compile_options` |
| `is_stats` | `is__stats` |

## Build and query

On Windows, run the project preset from an initialized x64 or x86 MSVC Developer Command Prompt in the repository root. The build uses the root hook to compile `src\infoschema.c` into the amalgamation and places the shell and DLL in `out\bin`.

```bat
sqlite_msbuild_extra.bat
out\bin\sqlite3.exe :memory:
```

On Linux, build with the [GCC instructions](tool/README.md) and open `"$GCC_HARNESS/out/bin/sqlite3" :memory:`. A new connection to the custom build can query the registered functions immediately.

```sql
SELECT * FROM is__functions;
SELECT * FROM pragma_function_list() ORDER BY builtin, name, narg;
```

Both queries return `name`, `builtin`, `type`, `enc`, `narg`, and `flags`. Overloads have individual rows. For a shorter result, try `SELECT name, narg FROM is__functions WHERE name = 'abs';`.

```sql
SELECT sqlite_compileoption_used('EXTRA_AUTOEXT') AS dispatcher;
SELECT name FROM pragma_module_list WHERE name = 'is__functions';
```

## Databases on this connection

```sql
ATTACH ':memory:' AS aux;
SELECT seq, name, file FROM is__databases;
DETACH aux;
```

The list follows native attachment order. Creating a temporary table also makes the connection's `temp` database visible.

## Connection registries

```sql
SELECT seq, name FROM is__collations;
SELECT name FROM is__modules ORDER BY name;
SELECT name FROM is__pragmas WHERE name LIKE 'table%';
```

`is__collations` includes collations registered on the querying handle. `is__modules` lists the live module registry, excluding names that match SQLite’s case-sensitive `GLOB 'is__*'`. SQLite can register a table-valued PRAGMA module when a statement first uses it.

## Compile options

```sql
SELECT name, value FROM is__compile_options WHERE name IN ('EXTRA_AUTOEXT', 'THREADSAFE');
```

A flag such as `EXTRA_AUTOEXT` has an empty text value. A setting such as `THREADSAFE=1` becomes `('THREADSAFE', '1')`. The first equals sign separates the name from the complete suffix.

## Main tables and views

```sql
CREATE TABLE main.widget(id INTEGER PRIMARY KEY, code TEXT);
CREATE TEMP TABLE widget(local_code);
SELECT rowid, name, sql FROM is__tables WHERE name = 'widget';
SELECT name, sql FROM is__views;
```

The catalog shortcuts read `main.sqlite_schema` in the current transaction. The query above returns the main table's stored creation SQL. Temporary and attached objects have their own catalogs.

```sql
CREATE INDEX main.widget_code ON widget(code);
CREATE TRIGGER main.widget_changed AFTER UPDATE OF code ON widget BEGIN SELECT NEW.code; END;
SELECT name, tbl_name, sql FROM is__indexes;
SELECT name, sql FROM is__triggers;
```

`is__tables` and `is__indexes` exclude names matching `sqlite_*`. Use `is__main_sqlite_schema` to see internal objects such as `sqlite_sequence` and automatic indexes. The shortcuts return definitions currently visible in the main transaction.

## Main schema catalog

```sql
SELECT * FROM is__main_sqlite_schema;
```

This virtual table returns `rowid, type, name, tbl_name, sql` from `main.sqlite_schema` in the current transaction, ordered by `type, tbl_name, name`. The first column is the catalog entry’s own integer rowid. An explicit index can sort before its table and still have a larger rowid. Both this virtual table and the companion `main_schema` view include SQLite-internal entries such as automatic indexes and `sqlite_sequence`. Automatic indexes can have SQL NULL in the `sql` column. The [reference query](docs/dev/spec/shortcuts.md#is__main_sqlite_schema) gives the exact SQL.

The read-only `pragma_schema` module accepts a schema name at query time. After activation, the companion's `_catalog` accepts the same argument. The qualifier says where the virtual table lives. The argument says which database to inspect.

```sql
ATTACH ':memory:' AS aux;
CREATE TABLE aux.example(id);
SELECT * FROM pragma_schema('aux');
SELECT isa();
SELECT * FROM information_schema._catalog('aux');
DETACH aux;
```

Both forms default to `main` when the argument is omitted. Query arguments can be bound parameters. SQL `NULL` and blank text select `main`.

You can also create a named catalog table. Its creation argument sets the default for scans that omit a query argument.

```sql
CREATE VIRTUAL TABLE temp.catalog_preview USING pragma_schema(main);
SELECT rowid, type, name, tbl_name, sql FROM temp.catalog_preview;
DROP TABLE temp.catalog_preview;
```

## Database statistics

The companion `stats` view uses the local `_stats` helper for `main`. Call the helper with a schema name to read that schema's header values, journal mode, and object counts. Inventory counts still describe the calling connection. An omitted argument, SQL NULL, or an empty string selects `main`.

`is__stats` returns sixteen rows in this order. Its two columns, `name` and `value`, preserve the storage class of each measurement.

| Measurements | Keys |
| --- | --- |
| SQLite build | `sqlite_version`, `source_id` |
| Main database | `schema_version`, `application_id`, `user_version`, `journal_mode` |
| Connection and build inventories | `databases`, `functions_distinct`, `collations`, `modules`, `pragmas`, `compile_options` |
| Main catalog | `tables`, `views`, `indexes`, `triggers` |

```sql
SELECT name, value FROM is__stats WHERE name IN ('journal_mode', 'functions_distinct', 'tables');
```

The counts read the corresponding `is__*` virtual tables. `functions_distinct` counts distinct names. `modules` excludes names matching `is__*`, and `indexes` excludes names matching `sqlite_*`. The count queries use ordinary SQLite name resolution, so a same-named table in `temp` can change the result.

## Activate the information schema

A default build attaches a private in-memory database called `information_schema` when a connection opens. It creates a fixed `_catalog` table using `pragma_schema`. The `main_schema` view reads its five columns, including the original catalog rowids. The view prefix applies to `main_schema`. The `modules` view reads the local `_modules` table and returns the complete native module registry in name order, including `is__*` names. Both can be read under either `trusted_schema` setting. The `collations`, `compile_options`, `functions`, and `pragmas` views also read local `pragma_schema` instances backed by native PRAGMAs. These views work with either `trusted_schema` setting and keep their usual columns and ordering. The `databases` view reads native `PRAGMA database_list` through the local `_databases` table and lists the current connection's schemas in `seq` order. The compile options view splits each option at the first equals sign. The `tables`, `views`, `indexes`, and `triggers` views read their corresponding local catalog helpers for `main`. Call `_tables`, `_views`, `_indexes`, or `_triggers` directly to select another schema. An omitted argument, SQL NULL, or an empty string selects `main`. The attachment consumes one SQLite attachment slot and also works when the main database is opened read-only. A failure during automatic activation is a connection-open error.

```sql
SELECT isa();
SELECT * FROM information_schema.main_schema;

DETACH DATABASE information_schema;
SELECT isa('metadata', 'app_');
SELECT * FROM metadata.app_main_schema;
SELECT * FROM metadata.app_compile_options;
SELECT * FROM metadata.app_modules;
SELECT * FROM metadata.app_indexes;
ATTACH ':memory:' AS catalog_example;
CREATE TABLE catalog_example.sample(value);
SELECT * FROM metadata._tables('catalog_example');
SELECT name, value FROM metadata._stats('catalog_example') WHERE name IN ('journal_mode', 'tables');
DETACH DATABASE catalog_example;
SELECT * FROM metadata.app_stats;
DETACH DATABASE metadata;
SELECT isa('metadata', 'is__');
SELECT * FROM metadata.is_functions;
```

Call `isa` from top-level SQL with zero to two TEXT arguments for the alias and view prefix. Omitted or empty arguments use `information_schema` and an empty prefix when creating the companion. The alias must be a valid identifier and cannot be a SQLite keyword, `main`, or `temp`. An exact case-insensitive prefix of `is__` loses its final underscore, so `is__` gives the view `is_functions`. Once a companion is attached, valid calls return `0` and leave it as it is. To change the alias or prefix, use SQLite's `DETACH DATABASE` and then call `isa` with the new arguments. Creating a companion at a free alias also works inside a transaction or savepoint. Its initial views survive rollback.


| Companion view | Columns |
| --- | --- |
| `functions` | `name, builtin, type, enc, narg, flags` |
| `modules` | `name` |
| `collations` | `seq, name` |
| `pragmas` | `name` |
| `databases` | `seq, name, file` |
| `compile_options` | `name, value` |
| `tables` | `name, sql` |
| `views` | `name, sql` |
| `indexes` | `name, tbl_name, sql` |
| `triggers` | `name, sql` |
| `stats` | `name, value` |

To skip automatic activation for future opens, set `OMIT_INFOSCHEMA_AUTOACTIVATE=1` before opening the connection. Any nonempty value opts out, while an empty or unset value allows the default. To compile out automatic activation, define `SQLITE_OMIT_INFOSCHEMA_AUTOACTIVATE` when building SQLite. With either opt-out, the first `isa` call can choose a custom alias and prefix. [Build and launch examples](tool/README.md#choose-the-autoactivation-policy)

## Stored views and triggers

The reflection tables operate on the connection that executes the SQL. They expose engine metadata such as build options, database metadata such as attachments and settings, and schema metadata such as main-table and view definitions. The extension sets `SQLITE_VTAB_INNOCUOUS` on each table so stored views and triggers can read it with `trusted_schema=OFF`.

Here the application attaches an in-memory database and creates two companion views over the public shortcuts. The table listing still describes `main`.

```sql
PRAGMA trusted_schema=OFF;
ATTACH ':memory:' AS info_schema;
CREATE VIEW info_schema.build_options AS SELECT name, value FROM is__compile_options;
CREATE VIEW info_schema.main_tables AS SELECT name, sql FROM is__tables;
SELECT * FROM info_schema.build_options WHERE name = 'THREADSAFE';
SELECT name FROM info_schema.main_tables;
DETACH info_schema;
```

The innocuous declaration belongs to each Info Schema virtual table. A view that selects a native `pragma_*` virtual table directly is subject to that table’s own declaration. The reflection queries use ordinary SQLite name and function resolution on the caller’s connection. Substituted backing objects and application-defined function overrides can therefore affect what a read returns or invokes. The connection’s authorizer continues to govern the underlying reads. [SQLite virtual-table options](https://sqlite.org/c3ref/c_vtab_constraint_support.html#sqlitevtabinnocuous)

## Upgrading from v0.5.0

Version 0.6.0 registers the reflection tables under the following SQL names. Update queries, scripts, and stored definitions that refer to the extension.

| v0.5.0 | v0.6.0 |
| --- | --- |
| `databases` | `is_databases` |
| `tables` | `is_tables` |
| `views` | `is_views` |
| `indexes` | `is_indexes` |
| `triggers` | `is_triggers` |
| `funcs` | `is_funcs` |
| `colls` | `is_colls` |
| `mods` | `is_mods` |
| `pragmas` | `is_pragmas` |
| `comps` | `is_comps` |
| `stats` | `is_stats` |

For example, change `SELECT name, narg FROM funcs` to `SELECT name, narg FROM is_funcs` when you intend to list functions. An application table called `funcs` still has its original name and data. A table or view called `is_funcs` can also take precedence over the new module. Check which object each reference means before editing it.

SQLite preserves the definitions already stored in the database. You can inspect the persistent views and triggers in `main` with this query.

```sql
SELECT type, name, sql
FROM main.sqlite_schema
WHERE type IN ('view', 'trigger')
ORDER BY type, name;
```

In a transaction, drop and recreate each affected view or trigger, preserving its name, columns, trigger conditions and application logic. Change the reflection source in its defining SQL. An unresolved legacy reference can surface when a view is read or a trigger fires. Verify both operations after reopening the file. A caller-created companion view, such as `info_schema.main_tables` above, can keep its own name and read from `is_tables`.

## Python

Use the Python environment linked to the custom library. A fresh application connection has the same shortcuts as the shell.

```python
from contextlib import closing
import sqlite3

with closing(sqlite3.connect(":memory:")) as db:
    print(db.execute("SELECT name, narg FROM is__functions WHERE name = 'abs'").fetchall())
```

The [GCC/Conda setup and pytest commands](tool/README.md#run-pytest-with-the-custom-library) verify the loaded library against the build. The [shortcut reference](docs/dev/spec/shortcuts.md) gives the native SQL for each table. Each [GitHub release](https://github.com/pchemguy/SQLiteInfoSchema/releases) includes the extension source and its SHA-256 checksum.
