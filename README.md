---
projects:
  - https://chatgpt.com/g/g-p-6a60b416edf081918615b69ac96e4304
  - https://chatgpt.com/g/g-p-6a660e31e55c8191805f7e5893694e70
urls:
---

# SQLite Info Schema Extension

SQLite Info Schema exposes live database structure, connection registries, build options, and statistics as read-only views. The extension is built into a custom SQLite library. It registers the SQL interfaces `infoschema_helper` and `isa()` on each connection. A default build also attaches the in-memory `information_schema` database when a connection opens.

Development uses [SDD Manager](SDD-MANAGER.md). See the [AI-assisted development disclosure](AI_DISCLOSURE.md).

## Build and query

On Windows, run the project preset from an initialized x64 or x86 MSVC Developer Command Prompt in the repository root. The root hook compiles `src\infoschema.c` into the amalgamation. The shell and DLL are in `out\bin`.

```bat
sqlite_msbuild_extra.bat
out\bin\sqlite3.exe :memory:
```

On Linux, follow the [GCC build instructions](tool/README.md) and open `"$GCC_HARNESS/out/bin/sqlite3" :memory:`. Use `isa()` to ensure the companion is attached before querying it. This call also works on a build configured for manual activation.

```sql
SELECT isa();
SELECT name, narg FROM information_schema.functions WHERE name = 'abs';
SELECT sqlite_compileoption_used('EXTRA_AUTOEXT') AS dispatcher;
SELECT name FROM information_schema.modules WHERE name = 'infoschema_helper';
```

## Companion views and helpers

| View | Backing table | Columns |
| --- | --- | --- |
| `main_schema` | `~catalog` | `rowid, type, name, tbl_name, sql` |
| `databases` | `~databases` | `seq, name, file` |
| `tables` | `~tables` | `name, type, ncol, wr, strict, sql` |
| `views` | `~views` | `name, type, ncol, wr, strict, sql` |
| `tables_columns` | `~tables_columns` | `table_name, cid, name, type, notnull, dflt_value, pk, hidden` |
| `views_columns` | `~views_columns` | `view_name, cid, name, type, notnull, dflt_value, pk, hidden` |
| `indexes` | `~indexes` | `name, tbl_name, sql` |
| `triggers` | `~triggers` | `name, sql` |
| `functions` | `~functions` | `name, builtin, type, enc, narg, flags` |
| `collations` | `~collations` | `seq, name` |
| `modules` | `~modules` | `name` |
| `pragmas` | `~pragmas` | `name` |
| `compile_options` | `~compile_options` | `name, value` |
| `stats` | `~stats` | `name, value` |

The companion views work with either `trusted_schema` setting. The database list includes the companion and other attachments. It includes `temp` when the connection has opened it. The `modules` view excludes names matching `pragma_*`. Its backing table `"~modules"` lists the full registry on the calling connection. Preparing SQL that uses a table-valued PRAGMA can add a module to that registry. Compile options split at the first equals sign. A bare option or an empty suffix has value `''`. See the [reference queries](docs/dev/spec/shortcuts.md) for row membership and ordering.

SQLite accepts a view definition over a table-valued PRAGMA with either `trusted_schema` setting. Reading that view can fail with `unsafe use of virtual table` when `trusted_schema` is off, even though the same table-valued PRAGMA works in a top-level query. The [native PRAGMA trust tests](infoschema/tests/test_trusted_schema_pragmas.py) demonstrate this for 16 PRAGMAs using views in an attached in-memory database. The Info Schema views use local `infoschema_helper` instances declared `SQLITE_VTAB_INNOCUOUS` so they can be queried with either setting.

```sql
SELECT seq, name, file FROM information_schema.databases;
SELECT name, value FROM information_schema.compile_options WHERE name IN ('EXTRA_AUTOEXT', 'THREADSAFE');
CREATE TABLE main.widget(id INTEGER PRIMARY KEY, code TEXT UNIQUE);
CREATE VIEW main.widget_view AS SELECT code FROM widget;
SELECT name, type, ncol FROM information_schema.tables WHERE name = 'widget';
SELECT name, type, ncol FROM information_schema.views WHERE name = 'widget_view';
SELECT rowid, name, sql FROM information_schema.main_schema;
```

The catalog and typed listings read the metadata visible in the caller's transaction. The mixed catalog includes SQLite-internal entries and preserves their original catalog rowids. An automatic index can have SQL NULL in the `sql` column. Table and index listings exclude names matching `GLOB 'sqlite_*'` by default.

Query `infoschema_helper` directly for a catalog or use the companion's `~catalog`, `~tables`, `~views`, `~indexes`, `~triggers`, and `~stats` helpers for a selected schema. Double-quote helper identifiers in SQL. An omitted argument, SQL NULL, or blank text selects `main` in the companion and the eponymous `infoschema_helper` form. A supplied argument can be a bound parameter. The text `'NULL'` selects an attachment literally named `NULL`.

```sql
ATTACH ':memory:' AS aux;
CREATE TABLE aux.example(id);
CREATE VIEW aux.example_view AS SELECT id FROM example;
SELECT * FROM infoschema_helper('aux');
SELECT * FROM infoschema_helper WHERE schema = 'aux';
SELECT * FROM information_schema."~tables"('aux');
SELECT * FROM information_schema."~views"('aux');
SELECT * FROM information_schema."~table_xinfo"('aux', 'example');
SELECT * FROM information_schema."~tables_columns"('aux');
SELECT * FROM information_schema."~views_columns"('aux');
SELECT name, value FROM information_schema."~stats"('aux') WHERE name IN ('journal_mode', 'tables');
DETACH aux;
```

The `tables` and `views` views and their backing helpers return `name, type, ncol, wr, strict, sql`. SQLite supplies the table-list classification, column count including generated and hidden columns, and the WITHOUT ROWID and STRICT flags. The selected schema's catalog supplies `sql`. A view's type is `'view'`. The table helper includes ordinary, virtual and shadow tables and sorts by type and name. The view helper sorts by name. The public views read `main` and sort by name. See the [helper reference queries](docs/dev/spec/shortcuts.md#companion-relation-helpers).

SQLite can report `ncol = 0` for a view whose columns it has yet to resolve, such as when another schema has a view of the same name. The helper returns that native value.

Use `"~table_xinfo"(schema, table)` for individual column metadata. It returns `cid, name, type, notnull, dflt_value, pk, hidden` in native `PRAGMA schema.table_xinfo(table)` order, including generated and hidden columns. Omit an argument or pass SQL NULL or blank text to use its default, `main` for the schema and `sqlite_schema` for the table. A one-argument call such as `"~table_xinfo"('aux')` reads `aux.sqlite_schema`. Both arguments can be bound. The helper reads tables, views, and virtual tables with either `trusted_schema` setting, independently of `hide_system`. See the [native comparison queries](docs/dev/spec/shortcuts.md#companion-column-metadata).

Use `"~tables_columns"(schema)` and `"~views_columns"(schema)` to read columns of all listed tables or views in one database. Each row starts with the table or view name and includes the seven `table_xinfo` fields. Table column listings follow the companion's `hide_system` setting. View column listings include every listed view. An omitted, NULL, or blank schema selects `main`, as do the public `tables_columns` and `views_columns` views.

The statistics rows cover SQLite version and source ID, database header values and journal mode, the connection and build inventories, and catalog counts. Catalog counts come from the corresponding helpers for the effective schema. `functions_distinct` counts unique function names. The module count excludes names matching `pragma_*`. The text or integer storage class of each value is preserved. All schema-aware public views, including `stats`, use `main`. See the [statistics query](docs/dev/spec/shortcuts.md#stats) for all sixteen keys.

## Show SQLite system objects

Activation inserts `hide_system` with integer `1`. Set it to numeric `0` or text `'0'` to include names matching `sqlite_*` in the companion table and index listings and their stats counts. Numeric `1` and text `'1'` both hide them. Other values and an absent property use that same default. Each plain insert replaces the previous value for this property.

```sql
INSERT INTO information_schema."~config"(property, value) VALUES ('hide_system', 0);
SELECT name FROM information_schema.indexes;
INSERT INTO information_schema."~config"(property, value) VALUES ('hide_system', 1);
```

At the start of a `"~tables"` or `"~indexes"` scan, `infoschemaCatalogFilter()` matches the helper's token against the active companion recorded on the connection. It uses `sqlite3_mprintf()` to qualify `"~config"` with that companion's alias and inserts the lookup into the scan's filter. For example, `metadata."~tables"('aux')` reads `hide_system` from `metadata."~config"` and scans `aux.sqlite_schema`. See the [helper reference queries](docs/dev/spec/shortcuts.md#companion-relation-helpers).

SQLite reads the setting when the scan executes. Companion stats count rows returned by the catalog helpers. Table and index totals follow the filter, and the view total counts every view. Independently created table, index, and stats helpers use a fixed `sqlite_*` exclusion.

Configuration writes follow SQLite transactions. A fresh companion starts with the default value. Commit or roll back pending configuration writes before detaching.

## Activation and custom names

Call `isa([name [, prefix]])` from top-level SQL. Both arguments are text and default to `information_schema` and an empty prefix. A nonempty alias or prefix must start with an ASCII letter or underscore and may contain digits after the first character. The alias cannot be a SQLite keyword, `main`, or `temp`. The prefix is applied verbatim to the view names. A valid call returns zero. If the companion is already active, the call is a no-op. To change the alias or prefix, detach the companion and activate it again. The prefix applies only to views. Helpers and the `"~config"` table retain their fixed names, such as `metadata."~config"` with alias `metadata`.

```sql
DETACH DATABASE information_schema;
SELECT isa('metadata', 'app_');
SELECT * FROM metadata.app_main_schema;
SELECT * FROM metadata.app_modules;
```

The companion consumes one attachment slot and can be created with a read-only main database. Automatic activation failure causes connection open to fail. Manual creation works inside a caller transaction or savepoint and its initial companion objects survive rollback.

Set `OMIT_INFOSCHEMA_AUTOACTIVATE=1` before opening a connection to opt out of automatic activation. Any nonempty value opts out. Define `SQLITE_OMIT_INFOSCHEMA_AUTOACTIVATE` at build time to omit automatic activation. Either policy leaves `isa()` available. See [build and launch examples](tool/README.md#choose-the-autoactivation-policy).

## Upgrade to `infoschema_helper`

Replace `pragma_schema` with `infoschema_helper` in direct queries and in stored views or triggers that query the module by name. For a persistent virtual table declared with `USING pragma_schema`, save its definition and drop the table with a build that still registers the old module. After upgrading, recreate it with `USING infoschema_helper`, keeping its table name and arguments so dependent views and triggers can resolve it again.

Use `schema` in direct queries and stored SQL that refer to the hidden column by its former name, `schema_name`.

## Upgrade from legacy shortcuts

Version 0.18.0 removes the twelve built-in shortcut modules. For client queries and TEMP views, use the following qualified views after activating the companion. An application object with a matching old name follows ordinary SQLite name resolution.

| Retired module | Default companion view | Selector for a same-schema named instance |
| --- | --- | --- |
| `is__main_sqlite_schema` | `information_schema.main_schema` | Omit the second creation argument |
| `is__databases` | `information_schema.databases` | `database_list` |
| `is__tables` | `information_schema.tables` | `tables` |
| `is__views` | `information_schema.views` | `views` |
| `is__indexes` | `information_schema.indexes` | `indexes` |
| `is__triggers` | `information_schema.triggers` | `triggers` |
| `is__functions` | `information_schema.functions` | `function_list` |
| `is__collations` | `information_schema.collations` | `collation_list` |
| `is__modules` | `information_schema.modules` | `module_list` |
| `is__pragmas` | `information_schema.pragmas` | `pragma_list` |
| `is__compile_options` | `information_schema.compile_options` | `compile_options` |
| `is__stats` | `information_schema.stats` | `stats` |

For persistent views and triggers, inspect their stored definitions and recreate the affected objects in a transaction. SQLite requires a persistent view's sources to reside in its own schema or be available as eponymous modules. Create a named `infoschema_helper` instance in the same schema for the source you need. The optional schema creation argument sets the default for catalog and statistics scans and leaves inventory selectors connection-wide. For full catalog reads, the eponymous `infoschema_helper` is also available. Apply an explicit `ORDER BY` when a stored query depends on row order.

```sql
PRAGMA trusted_schema = OFF;
SELECT type, name, sql FROM main.sqlite_schema
WHERE type IN ('view', 'trigger') ORDER BY type, name;

CREATE VIRTUAL TABLE main.reflection_functions USING infoschema_helper(NULL, 'function_list');
CREATE VIEW main.app_functions AS
  SELECT name, narg FROM reflection_functions ORDER BY builtin, name, narg;
SELECT * FROM main.app_functions WHERE name = 'abs';
```

Keep each object's original name and application logic during migration. Verify views and firing triggers after reopening the file. The named instances are innocuous and underlying reads still follow the SQLite authorizer. A custom prefix previously shortened by activation now appears verbatim in every companion view name, so update affected qualified references as well.

## Python

Use a Python environment linked to the custom library.

```python
from contextlib import closing
import sqlite3

with closing(sqlite3.connect(":memory:")) as db:
    db.execute("SELECT isa()")
    print(db.execute("SELECT name, narg FROM information_schema.functions WHERE name = 'abs'").fetchall())
```

The [GCC/Conda setup and pytest commands](tool/README.md#run-pytest-with-the-custom-library) verify the library in use. Each [GitHub release](https://github.com/pchemguy/SQLiteInfoSchema/releases) includes the extension source and its SHA-256 checksum.
