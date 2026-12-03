# Architecture

The shortcuts in [PROJECT.md](PROJECT.md) share one read-only SQLite virtual table implementation. Each name selects a fixed reflection query. The extension owns the shortcut definitions. SQLite owns the schema, connection registries, and build information those queries read.

## Registration on a new connection

The custom build includes `infoschema.c` in the amalgamation and enables `SQLITE_ENABLE_INFOSCHEMA`. On connection initialization, SQLite's `SQLITE_EXTRA_AUTOEXT` hook invokes the generated `sqlite3ExtraAutoExtInit(db)` dispatcher. Its Info Schema entry calls `sqlite3InfoschemaInit(db)`, which delegates to `infoschemaInit(db)`. The integration points are in the [build harness](../../sqlite_msbuild.bat), [dispatcher generator](../../tool/patch_sqlite_misc_autoext.tcl), and [extension template](../../src/infoschema.c).

All SQL object registration calls occur inside `infoschemaInit`. It starts with `is__main_sqlite_schema` and follows with the other `is__*` definitions in their established order. For each name it calls `sqlite3_create_module` with the supplied connection, the shared `sqlite3_module`, and a pointer to the shortcut's immutable definition. It stops at the first registration error and returns the SQLite result code through the dispatcher. It then registers the `pragma_schema` module for both eponymous access and named instances and the three DIRECTONLY arities of `isa`. By default, its guarded startup block invokes `infoschemaInitActivate` after registrations. The guard checks the current process environment on each open and is compiled out with `SQLITE_OMIT_INFOSCHEMA_AUTOACTIVATE`. Reflection queries run when a shortcut is scanned.

Each `is__*` name is an eponymous-only virtual table. SQLite can resolve `FROM is__functions` directly from the module registration. The module leaves `xCreate` and `xUpdate` unset, so it creates no catalog rows and exposes no writes. Ordinary SQLite name resolution applies if a stored table or view has the same name. See SQLite's [virtual table mechanism](https://sqlite.org/vtab.html#eponymous_only_virtual_tables) and [module registration API](https://sqlite.org/c3ref/create_module.html).

The shared `infoschemaConnect` declares each table and calls `sqlite3_vtab_config(db, SQLITE_VTAB_INNOCUOUS)` before publishing its wrapper. This permits stored views and triggers to read the public table when trusted schema is disabled. SQLite prepares the fixed backing SELECT separately on the same connection. It uses that connection's name resolution, function registrations and authorizer. A companion view in an attached schema can reference the public table by its unqualified name.

## Activation ownership

Manual SQL and automatic startup call the same activator on the invoking handle. SQLite client data owns the saved alias, effective prefix, and catalog view identity. The activator reads native `PRAGMA database_list` to find attachments and verifies the stored view SQL and ownership token before detaching an existing schema. The schema builder appends DDL for `_catalog` and the local named inventory instances before appending the view DDL. The ownership-marked catalog view reads `main` through `_catalog`, an instance of the read-only `pragma_schema` module. The module inventory view reads the local `_modules` instance of `pragma_schema`. The `_modules`, `_collations`, `_compile_options`, `_functions`, and `_pragmas` instances each declare their own columns and scan a native PRAGMA on the calling connection. The database, type-specific catalog, and statistics views reference their matching unqualified `is__` modules. The activator shortens the exact prefix `is__`, in any letter case, to keep those view and module identifiers distinct.

## Query execution and ownership

| Lifetime | Data and responsibility |
| --- | --- |
| Custom SQLite library | Each immutable shortcut definition contains its public name, declared columns, and backing `SELECT`. All connections share these definitions and the module callbacks. |
| Virtual table on one connection | The table retains the calling `sqlite3 *` and its definition. A named catalog instance also owns its schema-qualified backing SQL. When SQLite connects the virtual table, the module declares the columns from the relevant catalog or shortcut definition. |
| One open cursor | The cursor owns its prepared statement and scan position. It executes the backing query on the table's connection and forwards the current row's SQLite values to the outer query. A self-join or an interleaved statement can therefore scan the same shortcut independently. |

The mixed catalog and four type-specific shortcuts read `main.sqlite_schema`. The mixed catalog explicitly selects the native rowid as its first visible column. The shared `xColumn` forwards this integer with the other four values. The registry and database inventories query the active connection. `is__compile_options` splits the compile-option text at its first equals sign. A new scan sees the metadata visible to its connection and transaction. The cursor forwards SQLite values directly, preserving `NULL` index SQL. Declaring `is__stats.value` without a type lets integer and text measurements keep their native storage classes.

The backing query supplies the plain scan order defined in the brief. For `is__stats`, an internal ordinal orders the sixteen rows while the public result remains `name, value`. Its count subqueries read the inventory and type-specific catalog shortcuts on the same connection. The planner advertises a full scan and leaves outer predicates and explicit ordering to SQLite. This keeps joins, filters, and sorts correct across all shortcuts without a separate planning strategy for each one. A rescan finalizes the cursor's previous statement before preparing the next one on the same connection. Prepare and step errors propagate to the caller, and cursor cleanup finalizes any statement it owns.

## Verification

Fresh connections exercise the dispatcher and name registration. Comparing each shortcut with its native reflection query on the same connection tests its contents, order, and SQLite storage classes. Catalog fixtures can contain identically named objects in `main`, `temp`, and an attached database. A connection-local function distinguishes registration inventories across connections, and a self-join exercises cursor independence. Inventory comparisons use the same registration state because preparing a table-valued PRAGMA can add a module visible in `is__modules`.
