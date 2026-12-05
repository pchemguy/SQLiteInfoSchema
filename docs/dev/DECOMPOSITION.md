# Component decomposition

The components below live in [src/infoschema.c](../../src/infoschema.c). The [architecture](ARCHITECTURE.md) describes the build and connection lifecycle.

## Registration, definitions, and state

| Component | Responsibility and ownership |
| --- | --- |
| `sqlite3InfoschemaInit` and `infoschemaInit` | Dispatcher entry and initialization. Register one module and the three fixed arities of `isa`, then apply the startup activation policy. |
| `InfoschemaDef`, `infoschemaCatalogDef`, `infoschemaNamedDefs` | Immutable names, virtual table declarations, and backing SQL. Each entry in the named definition array also records the hidden schema column index or the inventory sentinel. |
| `InfoschemaVtab` | Owns the virtual table wrapper, any parsed creation default, and the token for a generated helper that uses companion state. Borrows the `sqlite3 *` and immutable definition. `base` is the first member. |
| `InfoschemaCursor` | Owns the active result statement, scan position and EOF flag, and the effective schema and table text for a column metadata scan. `base` is the first member. Each open cursor has separate state. |
| `InfoschemaActivation` | Connection client data owns the saved alias and the stored catalog view SQL containing its ownership token. SQLite invokes `infoschemaFreeActivation` to release it. |

## Virtual table callbacks

| Callback | Implementation and contract |
| --- | --- |
| `xCreate`, `xConnect` | `infoschemaCatalogConnect` parses the optional schema and selector, then calls `infoschemaConnect` to declare the source columns and apply `SQLITE_VTAB_INNOCUOUS`. It returns a wrapper only after successful declaration and configuration. It retains the parsed default for schema-aware sources and releases the temporary input for inventories. |
| `xDestroy`, `xDisconnect` | `infoschemaDisconnect` frees the creation default and wrapper. SQLite retains ownership of its connection. |
| `xBestIndex` | `infoschemaCatalogBestIndex` passes a usable hidden schema equality to the cursor and marks it handled. For individual column metadata, `infoschemaTableXinfoBestIndex` also passes usable schema and table equalities in argument order and records whether the schema occupies the first slot. A hidden equality whose input is unavailable rejects that join plan with `SQLITE_CONSTRAINT`. Other predicates and ordering are SQLite's responsibility. |
| `xOpen`, `xClose` | Allocate a cursor or finalize its statement and free it. |
| `xFilter`, `xNext` | Start or restart a scan and advance its result statement. Reset releases the previous statement and any retained argument text before preparing the next scan. |
| `xEof`, `xRowid` | Report end of scan and the virtual scan position, numbered from one. The full catalog's visible `rowid` column carries a distinct source value. |
| `xColumn` | Forward the current row through `sqlite3_result_value`. The compile-options branch splits the single native PRAGMA field into two text results. The column metadata branch returns its owned argument text for the hidden columns. |

The module descriptor supplies no `xUpdate`. A successful first or subsequent step sets either the current row or EOF and returns `SQLITE_OK`. Prepare, step and allocation errors propagate. Failure and early close release owned statements and memory.

## Scan paths

- **Catalog.** `infoschemaCatalogFilter` resolves the effective schema from the default or a supplied SQL value. It formats the identifier and projected schema text with SQLite's escaping primitives, then prepares and starts the full or typed query. The full catalog projects the source rowid. The typed definitions specify the type predicates and ordering. The table and index definitions exclude names matching `GLOB 'sqlite_*'` by default. For the companion instances, the ownership marker resolves the local config table and the scan's scalar SQL subquery reads its live setting. The config alias and the effective catalog schema are resolved separately.
- **Companion table and view metadata.** `infoschemaCatalogConnect` selects the six-column declaration and trailing hidden selector for the token-associated table and view helpers. `infoschemaCatalogFilter` qualifies `pragma_table_list()` with the owning companion's alias and `sqlite_schema` with the effective catalog schema. Only the table query adds the companion config lookup and system-name predicate. The query matches metadata to the selected schema case-insensitively and joins on catalog kind and name. The scan uses the existing cursor and error handling. Companion stats use the resulting row counts.
- **Column metadata.** `infoschemaCatalogFilter` resolves the schema selector. `infoschemaTableXinfoFilter` validates the table input and defaults omitted, NULL or blank names to `sqlite_schema`. It quotes the schema identifier and table literal, and prepares the native PRAGMA through `infoschemaScan`. The cursor forwards the seven native columns and releases its owned input copies on reset or close.
- **Relation column listings.** `infoschemaCatalogConnect` requires the active companion token for the two listing sources. `infoschemaCatalogFilter` passes the selected schema as a value to both providers and qualifies the catalog listing and `"~table_xinfo"` with the owner alias. Each correlated call supplies one relation name. The compound scan exposes the relation name, the seven native fields and the hidden effective schema through the shared cursor. Table membership reflects the catalog source's live visibility rule. View membership reflects the complete view listing.
- **Inventory.** `infoschemaFilter` prepares the chosen native PRAGMA on the active handle. `infoschemaCatalogColumn` splits a compile option at the first equals sign and forwards other inventory values unchanged.
- **Statistics.** `infoschemaStatsFilter` binds the effective schema, three schema-qualified header values, and counts from `PRAGMA pragma_list` and `PRAGMA compile_options`. The result query reads `pragma_journal_mode` for the effective schema and counts databases, distinct function names, collations, and modules through table-valued PRAGMAs. The module count applies `name NOT GLOB 'pragma_*'` to the registry. The query combines the four local helper counts via `UNION ALL` for the companion. An independent stats instance uses catalog predicates for its object counts. Temporary PRAGMA statements are finalized during setup. The cursor owns the ordered result statement.

## Activation routines

`infoschemaActivateSql` validates supplied value types and byte lengths, calls `infoschemaInitActivate`, and translates the result to integer zero or a SQLite error. The initializer calls the same C activator with default naming for startup. The caller frees any error string returned through the output parameter.

`infoschemaInitActivate` validates names, tests attachment ownership and checks the requested alias. A valid call on an already owned companion returns zero. `infoschemaNewViewSql` creates the marked catalog view definition. `infoschemaCreateSchemaSql` assembles DDL for the ordinary config table and named instances and appends the views. `infoschemaAttachMemory` executes the private memory attach while preserving the original connection flags. With an open caller transaction, `infoschemaFinishNewAttachment` commits or rolls back the new attachment's B-tree only. The activator records successful ownership after creation and attempts detach on failure. Temporary SQL strings are released on exit.

## Configuration storage

The companion owns `"~config"` as an ordinary strict table. SQLite owns its property values and transaction state. The key is TEXT with `ON CONFLICT REPLACE`. The strict `ANY NOT NULL` value preserves storage classes. Activation creates the table and inserts `hide_system = 1` in the companion setup batch. The table keeps its name when public views use a prefix.

## Verification ownership

The [repository layout](layout.md#tests-and-documentation) assigns native callback, SQL behavior, activation, and cross-interface tests. The [reference SQL](spec/shortcuts.md) supplies independent view results.
