# Component decomposition

SQL callers query the zero-argument shortcuts by name. SQLite calls a shared virtual table module to plan and execute each scan. The shortcut names, columns, and default orders are defined in the [project brief](PROJECT.md). The [architecture](ARCHITECTURE.md) defines their integration into the custom build.

## Registration and shortcut definitions

The generated dispatcher calls `int sqlite3InfoschemaInit(sqlite3 *db)`. That entry point returns the result of the private `static int infoschemaInit(sqlite3 *db)`. The latter starts with `is__main_sqlite_schema`, iterates the definitions and makes every `sqlite3_create_module` call itself. For each shortcut it passes the same module callback table and the address of that shortcut's definition as client data. It registers `pragma_schema` through one module descriptor whose shared creation and connection callback enables both eponymous access and named instances. A named catalog instance retains its creation default. Each inventory descriptor declares the columns for its native PRAGMA and reuses the fixed-statement cursor path. The compile options column callback splits each native text value at its first equals sign. All descriptors use the shared innocuous constructor. Only the catalog descriptor interprets constraints on the hidden schema argument. Catalog scans resolve the hidden query input per cursor and prepare a statement against the selected schema. The first registration failure stops the loop and propagates to the dispatcher. Both entry points are in the [extension template](../../src/infoschema.c).

| Internal type | Owner and fields |
| --- | --- |
| `InfoschemaDef` | One immutable entry per shortcut for the lifetime of the library. Three constant strings hold its SQL name (`zName`), the column declaration passed to `sqlite3_declare_vtab` (`zDecl`), and its fixed backing query (`zSql`). The declared columns and the query's projected columns correspond in number and order. |
| `InfoschemaVtab` | One connected table. Its first member is `sqlite3_vtab`. It borrows the caller's `sqlite3 *db` and a `const InfoschemaDef *` received through the module's client data. A named catalog table also owns the quoted backing SQL for its schema. |
| `InfoschemaCursor` | One active scan. Its first member is `sqlite3_vtab_cursor`. It owns a `sqlite3_stmt *`, a `sqlite3_int64` row number, and an end-of-scan flag. The base cursor's `pVtab` points to the connected table. |

The definitions own the following SQL details. The module can handle every shortcut using the same callbacks.

| Shortcuts | Column declarations and query ownership |
| --- | --- |
| `is__main_sqlite_schema` | Declares the visible column `rowid INTEGER` followed by `type`, `name`, `tbl_name` and `sql`, each declared `TEXT`. The fixed query projects the native rowid for all rows, including SQLite-internal entries. |
| `is__tables`, `is__views`, `is__indexes`, `is__triggers` | Declare the projected catalog columns as `TEXT`. Each query selects from `main.sqlite_schema`. The table and index queries exclude names matching `sqlite_*`. The corresponding statistics count rows from each virtual table. |
| `is__databases`, `is__functions`, `is__collations`, `is__modules`, `is__pragmas` | Match the native PRAGMAs' untyped visible columns. This preserves how SQLite compares values in an outer filter. For example, a one-argument function satisfies `narg = 1` and fails `narg = '1'`. |
| `is__compile_options`, `is__stats` | Declare `name` and `value` without a type. The `is__compile_options` query splits option text at the first `=`. The `is__stats` query reads SQLite version and header information directly, queries the virtual tables for counts, and sorts by an internal ordinal. Only the two public columns reach the cursor. |

The named catalog constructor decodes the optional schema argument and builds one quoted catalog read. It uses the mixed catalog's declaration and the shared innocuous setup. Drop and disconnect release the instance SQL. Each cursor prepares and finalizes its own scan statement.

## Information schema activation

`infoschemaInitActivate` takes the SQLite handle and normalized TEXT inputs. It returns a SQLite result code and an optional diagnostic allocated by SQLite. The caller releases the message with `sqlite3_free`. The `isa` callback checks storage classes and input byte lengths and returns integer zero or propagates the SQLite error. The initializer uses the same routine after successful registration and returns its result through the dispatcher. `infoschemaCreateSchemaSql` assembles the table DDL ahead of the view DDL. The activation coordinator executes the combined batch.

`InfoschemaActivation` owns the alias and catalog view SQL in connection client data. The catalog SQL contains a fresh ownership token. The activator checks the actual attachment inventory and the byte-exact stored definition. It returns success if the owned companion exists. For a new attachment, it allocates the alias and view SQL before mutating and records them after creating the catalog and local inventory tables followed by the catalog, inventory, type-specific catalog and statistics views. If a transaction is already open during a new attachment, the amalgamated build finishes the creation transaction on that private database’s B-tree only. The caller’s transaction and savepoints retain control of its other changes. It releases temporary SQL and attempts to detach a partially installed schema on failure.

The catalog module tracks the hidden schema column position for the full catalog and typed catalog declarations. Its planner binds that column when filtering by schema. Its cursor validates and resolves the schema, then formats the catalog identifier safely. Native inventory declarations have no schema column and take the fixed-query scan path.

The stats scan prepares the result statement for the selected schema. It binds header values and inventory counts from native PRAGMA statements, then reads the catalog counts in the result statement. The standard cursor owns and finalizes that statement. Native inventory scans have no hidden schema input, while the stats declaration uses the shared catalog schema argument.

## SQLite callback interfaces

| Callback | Inputs, result, and ownership |
| --- | --- |
| `xConnect` / `xDisconnect` | Connect receives the database handle and definition, calls `sqlite3_declare_vtab(db, zDecl)`, and then applies `SQLITE_VTAB_INNOCUOUS` with `sqlite3_vtab_config`. It hands SQLite a wrapper only after both calls succeed. On failure it frees the allocation, leaves the output null and returns the original SQLite result. Disconnect frees the wrapper. SQLite retains ownership of the database handle. |
| `xBestIndex` | Advertise one full scan (`idxNum = 0`) with zero constraint arguments. Leave constraints and requested sort order for SQLite to evaluate. |
| `xOpen` / `xClose` | Open allocates an empty cursor for this table. Close finalizes any statement it owns and frees the cursor, including when the caller stops after the first row. |
| `xFilter` / `xNext` | Filter starts or restarts the full scan. It finalizes the cursor's previous statement, resets the row number, prepares `zSql` with `sqlite3_prepare_v2` on the table's connection, and takes the first step. Next steps the same statement. |
| `xEof` / `xRowid` | Eof reports whether the cursor is past the last row. Rowid writes the current one-based scan position to SQLite's `sqlite3_int64 *` output. Metadata changes can give the same row number to a different row on a later scan. |
| `xColumn` | For zero-based column index `i` on a valid row, forward `sqlite3_column_value(stmt, i)` directly to `sqlite3_result_value`. For `is__main_sqlite_schema`, column zero supplies the declared `rowid` and preserves the source identifier through filtering and sorting. The cursor retains no pointer to that value across steps. |

`SQLITE_ROW` makes a row available and advances its number. `SQLITE_DONE` sets end-of-scan, including on the first step of an empty result. In both cases, `xFilter` or `xNext` returns `SQLITE_OK`. A failed prepare or step returns its SQLite error code. Failed allocations return `SQLITE_NOMEM`. Each failure path releases resources it acquired and preserves the original error during cleanup. The module leaves `xCreate`, `xDestroy`, and `xUpdate` unset. See SQLite's [module callback interfaces](https://sqlite.org/c3ref/module.html) and [column-value API](https://sqlite.org/c3ref/column_blob.html).

## Verification boundaries

- **Registration and declarations.** A fresh connection must expose every name. Compare the visible columns and declared types from `pragma_table_xinfo` with the definitions. The shortcut registrations add no rows to `main.sqlite_schema`.
- **Query definitions.** Compare each shortcut with its native query on the same connection and registration state. Check row order, storage classes, the integer/text comparison above, and `NULL` creation SQL for a constraint-generated index.
- **Cursor lifetime.** Interleave two scans of the same shortcut, close one early, and continue the other. Repeat a scan and exercise an empty result to check row numbering and end-of-scan handling.
