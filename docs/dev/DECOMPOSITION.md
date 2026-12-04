# Component decomposition

The generated dispatcher calls `sqlite3InfoschemaInit(db)`, which delegates to `infoschemaInit(db)`. The initializer registers the `pragma_schema` module and the three `isa` arities. The module serves eponymous catalog queries and application-created or companion-owned named instances. The [architecture](ARCHITECTURE.md) defines its integration into the custom build.

| Internal type | Owner and fields |
| --- | --- |
| `InfoschemaDef` | Immutable definition with a name, a column declaration, and backing SQL. `InfoschemaNamedDef` adds the index of the hidden schema column or a sentinel for inventories. |
| `InfoschemaVtab` | A connected table. Its first member is `sqlite3_vtab`. It borrows its SQLite handle and definition and owns the creation default where a schema argument applies. |
| `InfoschemaCursor` | An active scan. Its first member is `sqlite3_vtab_cursor`. It owns its prepared statement, a one-based scan position, and an end-of-scan flag. |

## Information schema activation

`infoschemaInitActivate` takes the SQLite handle and validated TEXT inputs. It returns a SQLite result code and an optional diagnostic allocated by SQLite. The caller releases the message with `sqlite3_free`. The `isa` callback checks storage classes and input byte lengths and returns integer zero or propagates the SQLite error. The initializer uses the same routine after successful registration and returns its result through the dispatcher. `infoschemaCreateSchemaSql` assembles the table DDL ahead of the view DDL. The activation coordinator executes the combined batch.

`InfoschemaActivation` owns the alias and catalog view SQL in connection client data. The catalog SQL contains a fresh ownership token. The activator checks the actual attachment inventory and the byte-exact stored definition. It returns success if the owned companion exists. For a new attachment, it allocates the alias and view SQL before mutating and records them after creating the all local named instances followed by their views. If a transaction is already open during a new attachment, the amalgamated build finishes the creation transaction on that private database’s B-tree only. The caller’s transaction and savepoints retain control of its other changes. It releases temporary SQL and attempts to detach a partially installed schema on failure.

The catalog module tracks the hidden schema column position for the full catalog, typed catalog, and statistics declarations. Its planner binds that column when filtering by schema. Its cursor validates and resolves the schema, then formats the catalog identifier safely. Native inventory declarations have no schema column and take the fixed-query scan path.

The stats scan prepares the result statement for the selected schema. It binds header values and inventory counts from native PRAGMA statements, then reads the catalog counts in the result statement. The standard cursor owns and finalizes that statement. Native inventory scans have no hidden schema input, while the stats declaration uses the shared catalog schema argument.

## SQLite callback interfaces

| Callback | Inputs, result, and ownership |
| --- | --- |
| `xConnect` / `xDisconnect` | The shared create and connect callback resolves the selector and optional schema default, calls `sqlite3_declare_vtab(db, zDecl)`, and then applies `SQLITE_VTAB_INNOCUOUS` with `sqlite3_vtab_config`. It hands SQLite a wrapper only after both calls succeed. On failure it frees the allocation, leaves the output null and returns the original SQLite result. Disconnect and destroy free the schema default and wrapper. SQLite retains ownership of the database handle. |
| `xBestIndex` | Use a usable equality constraint on the hidden schema column when present. Leave other constraints and ordering to SQLite. |
| `xOpen` / `xClose` | Open allocates an empty cursor for this table. Close finalizes any statement it owns and frees the cursor, including when the caller stops after the first row. |
| `xFilter` / `xNext` | Filter starts or restarts the full scan. It finalizes the cursor's previous statement, resets the row number, prepares the applicable fixed PRAGMA, catalog, or statistics statement on the table's connection, and takes the first step. Next steps the same statement. |
| `xEof` / `xRowid` | Eof reports whether the cursor is past the last row. Rowid writes the current one-based scan position to SQLite's `sqlite3_int64 *` output. Metadata changes can give the same row number to a different row on a later scan. |
| `xColumn` | For zero-based column index `i` on a valid row, forward `sqlite3_column_value(stmt, i)` directly to `sqlite3_result_value`. The mixed catalog's first visible column preserves the source rowid. Compile options split a raw column into two values and schema-aware scans keep their input column hidden. The cursor retains no pointer to that value across steps. |

`SQLITE_ROW` makes a row available and advances its number. `SQLITE_DONE` sets end-of-scan, including on the first step of an empty result. In both cases, `xFilter` or `xNext` returns `SQLITE_OK`. A failed prepare or step returns its SQLite error code. Failed allocations return `SQLITE_NOMEM`. Each failure path releases resources it acquired and preserves the original error during cleanup. The module supports named instances through `xCreate` and `xDestroy` and leaves `xUpdate` unset. See SQLite's [module callback interfaces](https://sqlite.org/c3ref/module.html) and [column-value API](https://sqlite.org/c3ref/column_blob.html).

## Verification boundaries

- Compare view columns and order with the [reference SQL](spec/shortcuts.md). Check declarations on backing instances with native `PRAGMA table_xinfo` and verify SQL storage classes through the views.
- Apply authorizer and fault-injection checks to the surviving module. Interleave, restart, and close individual cursors to exercise statement ownership.
