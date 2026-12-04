# SQLite Info Schema specification

SQLite Info Schema exposes live SQLite metadata through `pragma_schema` and the read-only companion views installed by `isa()`. The [reference SQL](spec/shortcuts.md) defines row membership, columns, values, and plain scan order for each companion view.

## Availability and SQL interface

- The custom build includes the extension in the SQLite amalgamation. The generated dispatcher calls `sqlite3InfoschemaInit(db)`, which delegates to `infoschemaInit(db)`. The initializer registers the `pragma_schema` module and three DIRECTONLY `isa` arities on that connection. A registration or automatic activation failure propagates through the dispatcher.
- A fresh connection has no built-in registrations for the twelve retired shortcuts. Stored tables, views, and application modules with the same names follow ordinary SQLite resolution. Opening an existing file preserves its stored SQL. See the [upgrade mappings](../../README.md#upgrade-from-legacy-shortcuts) for migrating ad hoc queries and persistent definitions.
- SQLite evaluates filters, joins, aggregates, limits, and caller-specified ordering normally. A plain companion view scan follows its reference query. Rows tied on every specified sort key can appear in either order. Include all tied rows when comparing function registrations.

## Stored-schema access

The constructor marks each `pragma_schema` virtual table `SQLITE_VTAB_INNOCUOUS`. The catalog eponymous form and named instances work in stored views and triggers with either `trusted_schema` setting. Persistent objects can read named instances in their own schema. The companion views obtain their rows from local named instances. The caller's authorizer governs reads from the underlying SQLite catalog and native PRAGMAs.

## Catalog queries and named instances

Register the exact name `pragma_schema` once on each connection through `infoschemaInit`. Its name has no prefix. The module is available when automatic activation is skipped or compiled out. It supports read-only eponymous queries and named virtual tables. After activation, the companion's `_catalog` is a named instance of the same module.

```sql
SELECT * FROM pragma_schema('aux');
SELECT * FROM information_schema._catalog('aux');
```

The qualifier `information_schema` identifies where the instance lives. The argument selects the catalog to scan on the current connection. With a custom companion alias, qualify `_catalog` with that alias.

```sql
CREATE VIRTUAL TABLE temp.primary_catalog USING pragma_schema;
CREATE VIRTUAL TABLE temp.aux_catalog USING pragma_schema(aux);
```

The optional creation argument is one SQLite identifier or a quoted schema name. An omitted argument, a bare case-insensitive `NULL` token, or an empty or whitespace-only string selects `main`. A quoted nonblank name denotes that literal schema name. For example, `USING pragma_schema('NULL')` can select an attachment named `NULL`. Preserve spaces and other characters in nonblank quoted names. Reject malformed or extra arguments at creation or connection. The argument identifies a schema on the current connection. If the schema is unavailable at scan time, the scan returns a SQLite error. The schema argument is interpreted as data.

A query can pass one SQL expression as the hidden `schema_name` input, including a bound parameter. With the argument omitted, a named instance uses its creation default and the eponymous form uses `main`. An explicit SQL `NULL` or empty or whitespace-only string selects `main`, even when the named instance has another creation default. Nonblank text selects the supplied schema name with its characters preserved, including leading and trailing spaces. The text `'NULL'` selects a database named `NULL`. Reject extra arguments, non-text values other than SQL `NULL`, and names with embedded NUL characters.

Every form exposes `rowid INTEGER`, `type TEXT`, `name TEXT`, `tbl_name TEXT`, and `sql TEXT`, in that column order. The hidden input is excluded from `SELECT *`. Its plain scan matches this query with the source schema substituted as a quoted identifier.

```sql
SELECT rowid, type, name, tbl_name, sql
FROM main.sqlite_schema
ORDER BY type, tbl_name, name;
```

The visible `rowid` is the native catalog rowid. Preserve SQL NULLs and include internal entries such as automatic indexes. A scan reads live rows visible in its connection and transaction. Independently open cursors retain their own positions. Read authorizer errors remain observable, and a later permitted scan can proceed. SQLite rejects row writes. The module works in views with `trusted_schema` set to either value.

## Named typed catalog instances

The optional second creation argument can select `tables`, `views`, `indexes`, or `triggers`. For example, `CREATE VIRTUAL TABLE temp.aux_tables USING pragma_schema(aux, 'tables')` creates a named instance whose omitted scan argument uses `aux`. The schema input uses the full catalog rules above. The four companion helpers use `main` as their creation default, so an omitted, SQL NULL, or blank query argument selects `main`.

The visible columns use TEXT declarations and preserve native catalog values. Their projections and scan order match the companion view table below. The hidden `schema_name` argument is excluded from star expansion. Tables and indexes exclude names matching `sqlite_*`; views and triggers include every matching object type. The helpers read the selected schema on the calling connection, work with either trust setting, and report native catalog read errors.

## Named native inventory instances

```sql
CREATE VIRTUAL TABLE temp.module_inventory USING pragma_schema(NULL, 'module_list');
SELECT name FROM temp.module_inventory ORDER BY name;
```

The optional second creation argument selects a connection-wide native inventory. Accept `module_list`, `collation_list`, `compile_options`, `function_list`, `pragma_list`, or `database_list` as a SQLite identifier or quoted name, case-insensitively. Apply the catalog creation grammar to any supplied schema token. It has no effect on inventory selection. Reject malformed or unknown source arguments. A named inventory instance accepts zero query arguments. The column order is given in the companion view table below. The module list declares `name TEXT`. The other inventories use untyped declarations. Compile option values split at the first equals sign, with empty text for a bare option or empty suffix.

Each inventory reads its native PRAGMA on the calling connection and returns all rows. Creating and scanning an instance adds no module registrations, including the table-valued PRAGMA wrapper. The normal read-only, authorizer, and stored-view trust rules apply.

## Named statistics instances

`CREATE VIRTUAL TABLE temp.schema_stats USING pragma_schema(aux, 'stats')` creates a named instance with an explicit creation default. The companion backing table `_stats` uses the `main` default. The hidden `schema_name` column follows the catalog argument rules. A companion scan with an omitted argument, SQL NULL, or empty text selects `main`.

The visible `name, value` columns are untyped and preserve the sixteen legacy measurement names, order, and SQLite value classes. The selected schema supplies the headers, journal mode, and object counts with the existing catalog filters. SQLite identity and inventory counts describe the calling connection. Function names are counted distinctly and every registered module contributes to the module count. The helper reads native PRAGMAs without registering table-valued PRAGMA wrappers and propagates authorization and other SQLite errors.

## Information schema activation

`isa()`, `isa(name)`, and `isa(name, prefix)` are the supported DIRECTONLY forms. Each supplied argument must be TEXT. Validate nonempty names and prefixes as identifiers before checking for an existing companion. The alias rejects SQLite keywords, including `NULL`, and the names `main` and `temp`, regardless of case. If the connection already has an owned companion, a valid call returns zero without altering any attachments or views. With no owned companion, omitted or empty arguments select the default alias `information_schema` and an empty prefix. The validated prefix is applied verbatim, including capitalization and trailing underscores. An occupied alias fails without changing the other database.

A default build activates the schema after registration on a successful connection open. `SQLITE_OMIT_INFOSCHEMA_AUTOACTIVATE` removes the automatic block. In a default build a nonempty `OMIT_INFOSCHEMA_AUTOACTIVATE` in the current process environment opts out for the connection being opened. Manual activation remains available with either control. Activation first creates local `_catalog`, `_tables`, `_views`, `_indexes`, `_triggers`, `_modules`, `_collations`, `_compile_options`, `_functions`, `_pragmas`, `_databases`, and `_stats` tables in the companion using the existing `pragma_schema` registration. The `<prefix>main_schema` view selects the five catalog columns from that local table in `type, tbl_name, name` order. The `<prefix>modules` view reads every name from local `_modules` in name order. The other companion views read the sources in the table below. All views work under either trust setting and use the effective view prefix.

| Base view name | Virtual table | Columns in order | Plain scan sort keys |
| --- | --- | --- | --- |
| `functions` | `_functions` | `name, builtin, type, enc, narg, flags` | `builtin, name, narg` |
| `modules` | `_modules` | `name` | `name` |
| `collations` | `_collations` | `seq, name` | `seq` |
| `pragmas` | `_pragmas` | `name` | `name` |
| `databases` | `_databases` | `seq, name, file` | `seq` |
| `compile_options` | `_compile_options` | `name, value` | `name` |
| `tables` | `_tables` | `name, sql` | `name` |
| `views` | `_views` | `name, sql` | `name` |
| `indexes` | `_indexes` | `name, tbl_name, sql` | `tbl_name, name` |
| `triggers` | `_triggers` | `name, sql` | `name` |
| `stats` | `_stats` | `name, value` | Source scan order |

The view queries preserve their sources' rows and SQLite values. Sort keys are ascending, and tied rows may appear in either order. The database view includes the companion and uses explicit sequence order. Failed backing table or view creation returns the SQLite error and leaves no successful ownership record for the failed attachment.

In the custom amalgamation, activation can create a companion at a free alias inside an open transaction or savepoint. The attachment, its backing table, and its initial views survive rollback. Subsequent caller changes follow SQLite’s normal transaction rules. Use SQLite's `DETACH DATABASE` to remove the companion explicitly. The next call can create a companion with new arguments. The function returns integer zero on success and a SQLite statement error with a code and message on failure. A failed operation preserves foreign attachments and follows SQLite’s authorization and error rules.

## Data visible to a scan

New scans reflect current connection and transaction state, including uncommitted DDL and subsequent rollback. The full catalog preserves native rowids and SQLite NULLs. A table named `sqliteXdemo` is eligible for the typed table listing because the underscore in `sqlite_` is literal. An overloaded function retains every registration. Compile-option suffixes preserve equals signs and quotes after the first equals sign.

The statistics keys and order are defined in the [reference query](spec/shortcuts.md#stats). The SQLite version, source ID, and journal mode have text values. The remaining values are integers. Inventory measurements read native PRAGMAs and use all registered modules. Preparing a table-valued PRAGMA for a comparison can change the registry. Read both comparison results with the same registrations in place.

## Cursor lifetime and errors

The module offers a full scan. Each cursor owns one backing statement on the calling connection. Every scan starts fresh. The cursor numbers its first available row 1 and increments the internal position for each subsequent row. This position is the virtual table's internal rowid. The full catalog's visible `rowid` column exposes the underlying catalog entry’s integer rowid. Outer filtering and sorting retain the respective identifiers. A later scan can assign a different row to a given position when metadata changes. Two scans of the same virtual table, including both sides of a self-join, have independent positions.

An empty result completes successfully. When stepping the backing statement produces `SQLITE_ROW`, the cursor exposes the row. `SQLITE_DONE` marks end-of-scan. In both cases `xFilter` or `xNext` returns `SQLITE_OK`. A failure to prepare or step the backing query must surface as a SQLite error to the caller. The callback preserves the original error code during cleanup. An allocation failure returns `SQLITE_NOMEM`.

Restart finalizes the previous backing statement before preparing the next one on the same cursor. Closing the cursor, including early finalization by its caller, releases its statement and the cursor itself. A failing operation releases the resources it acquired. Closing one cursor leaves another active cursor usable. The C interfaces and ownership of borrowed values are defined in the [component decomposition](DECOMPOSITION.md).

## Acceptance

| Check | Observable result in the custom build |
| --- | --- |
| New connections | Fresh handles have the single Info Schema module. Each retired name is absent from the registry and raises a missing-table error in the absence of an application object. Activation creates the twelve companion views and their local backing tables. |
| Schemas and catalogs | Compare full and typed catalogs with native SQLite queries. Check original rowids, internal objects, null index SQL, both trust settings, schema defaults, named creation defaults, query overrides, and authorization. |
| Live inventories | Compare all connection and build inventories with native PRAGMAs. A newly registered module contributes to both the modules view and the statistics count regardless of its name. |
| Statistics | Give main and an attachment different header values, journal modes, and object counts. Verify all sixteen measurements, including value storage classes and connection-wide counts. |
| Activation and stored SQL | Check both activation policies, literal prefixes, explicit detachment and recreation, caller transaction boundaries, and migration of a persistent view and trigger. |
| Read-only scans | Reject writes through the companion views and their named instances. Exercise independent scans, early close, restart, and authorization, prepare, allocation, and step errors. |
