# SQLite Info Schema specification

SQLite Info Schema exposes read-only virtual tables to SQL clients of the custom SQLite build. A client can inspect its own connection with a statement such as `SELECT * FROM is__functions;` as soon as the connection opens. The [shortcut reference queries](spec/shortcuts.md) define the public column names and order, row membership, values, and plain scan order for each shortcut.

## Availability and SQL interface

- The custom SQLite build includes the extension in the amalgamation. On each new connection, the enabled dispatcher calls `int sqlite3InfoschemaInit(sqlite3 *db)`. It delegates to `infoschemaInit(db)`, which makes every SQL object registration call on that handle. Initialization returns `SQLITE_OK` after registrations and any configured automatic activation succeed. `is__main_sqlite_schema` is the first call to `sqlite3_create_module`. The other modules follow in their established order. A registration failure stops further registrations and propagates its SQLite result code through the dispatcher.
- Each `is__*` shortcut is accessible by its registered name as an eponymous-only virtual table. All names in the reference must appear in `pragma_module_list` on a fresh connection. Registration adds no persistent or temporary schema objects. A stored table or view with a matching name follows SQLite's normal name resolution.
- A shortcut takes zero arguments and exposes only the columns in its reference query. An argument, a write through a shortcut (`INSERT`, `UPDATE`, or `DELETE`), or an attempt to `CREATE VIRTUAL TABLE` using its module must fail. The failed operation leaves the database contents and schema intact.
- Filters, joins, aggregates, `LIMIT`, and caller-specified ordering use normal SQLite semantics. In a plain scan, rows follow the order in the reference query. Rows equal on every specified sort key may occur in either order. `is__databases` retains SQLite's native database-list order. A comparison must preserve all rows and their multiplicities, including tied function registrations.

## SQL name resolution and upgrades

The [SQL reference](spec/shortcuts.md) lists the `is__*` shortcuts, including `is__main_sqlite_schema`. All shortcuts support bare and zero-argument scans. The separate catalog interface uses the unprefixed name `pragma_schema`. With automatic activation omitted and no application object of that name, a retired module name raises a missing-table error. An application object at either spelling follows SQLite’s ordinary lookup rules. For example, an application table called `funcs` can coexist with the reflection module `is__functions`.

Opening an existing file preserves its stored SQL. Applications migrate references that target the extension in client queries, persistent views and firing triggers. A companion view can keep its own name while its defining query uses the new source. [v0.9.0 migration guide](../../README.md#upgrade-virtual-table-names)

## Stored-schema access

The shared constructor marks every public table `SQLITE_VTAB_INNOCUOUS`. With `trusted_schema` set to either `OFF` or `ON`, a persistent view and a firing persistent trigger can read each shortcut after the database is reopened. The values and their storage classes follow the same-connection direct query. A view in a caller-attached in-memory `info_schema` can select an unqualified public shortcut. The mixed catalog and the four type-specific tables all describe `main`.

The application owns the handle and trust policy. The activator manages its own attachment and the application can manage its own schemas and registrations. A denied backing read propagates to the stored SQL caller. Ordinary name and function resolution applies inside the separate backing statement, including substitutions supplied on the connection. The [shortcut queries](spec/shortcuts.md) also retain the SQL first-equals split for compile options.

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

Each inventory reads its native PRAGMA on the calling connection and returns all rows. The module list includes `is__*` names. Creating and scanning an instance adds no module registrations, including the table-valued PRAGMA wrapper. The normal read-only, authorizer, and stored-view trust rules apply.

## Named statistics instances

`CREATE VIRTUAL TABLE temp.schema_stats USING pragma_schema(aux, 'stats')` creates a named instance with an explicit creation default. The companion backing table `_stats` uses the `main` default. The hidden `schema_name` column follows the catalog argument rules. A companion scan with an omitted argument, SQL NULL, or empty text selects `main`.

The visible `name, value` columns are untyped and preserve the sixteen legacy measurement names, order, and SQLite value classes. The selected schema supplies the headers, journal mode, and object counts with the existing catalog filters. SQLite identity and inventory counts describe the calling connection. Function names are counted distinctly and module names matching `is__*` are excluded. The helper reads native PRAGMAs without registering table-valued PRAGMA wrappers and propagates authorization and other SQLite errors.

## Information schema activation

`isa()`, `isa(name)`, and `isa(name, prefix)` are the supported DIRECTONLY forms. Each supplied argument must be TEXT. Validate nonempty names and prefixes as identifiers before checking for an existing companion. The alias rejects SQLite keywords, including `NULL`, and the names `main` and `temp`, regardless of case. If the connection already has an owned companion, a valid call returns zero without altering any attachments or views. With no owned companion, omitted or empty arguments select the default alias `information_schema` and an empty prefix. An exact case-insensitive prefix of `is__` loses its last underscore and retains the supplied letter case. An occupied alias fails without changing the other database.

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

In the custom amalgamation, activation can create a companion at a free alias inside an open transaction or savepoint. The attachment, its backing table, and its initial views survive rollback. Subsequent caller changes follow SQLite’s normal transaction rules. Use SQLite's `DETACH DATABASE` to remove the companion explicitly. The next call can create a companion with new arguments. The function returns integer zero on success and a SQLite statement error with a code and message on failure. A failed operation preserves foreign attachments and follows SQLite’s authorization and error rules. See the [inventory contract](features/007_898313b-inventory-views/FEATURE-SPEC.md) for all eleven migration mappings.

## Data visible to a scan

| Shortcuts | Required scope and values |
| --- | --- |
| `is__main_sqlite_schema` | Read the caller’s `main.sqlite_schema` including SQLite-internal entries such as automatic indexes and `sqlite_sequence`. Expose the source `rowid INTEGER`, then `type`, `name`, `tbl_name`, and `sql` declared `TEXT`. Forward the stored values and order a plain scan by `type, tbl_name, name`. |
| `is__tables`, `is__views`, `is__indexes`, `is__triggers` | Read the visible contents of `main.sqlite_schema` in the caller's transaction. All projected columns are declared `TEXT`. Return SQLite's stored creation SQL. Tables and indexes exclude names matching the case-sensitive pattern `sqlite_*`. A name beginning with `sqliteX` remains eligible. |
| `is__databases`, `is__functions`, `is__collations`, `is__modules`, `is__pragmas` | Preserve the native PRAGMAs' visible columns, their lack of declared types, and their SQLite values. Attached databases and the temporary database when present appear in `is__databases`. Function, collation, and module registrations reflect the querying connection. An overloaded function has one row per native registration. The module inventory includes the `pragma_schema` registration. `is__modules` excludes names matching the case-sensitive pattern `is__*` via `WHERE name NOT GLOB 'is__*'`. |
| `is__compile_options` | Return text `name` and `value` in columns declared without types. Split each raw compile option at its first equals sign. A bare flag and an option with an empty suffix both have value `''`. Preserve the entire remaining suffix, including further equals signs and quotation marks. |
| `is__stats` | Return exactly the sixteen keys in the reference sequence, once each, with only `name` and `value` visible. Both columns are declared without types. `sqlite_version`, `source_id`, and `journal_mode` have text values. All other values are integers. Database header settings and journal mode refer to `main`. Counts query the matching unqualified shortcut names. `functions_distinct` counts distinct names, and the other counts count rows. This includes the name filters for modules, tables, and indexes. Same-named objects can shadow the count sources under ordinary SQLite name resolution. |

A new scan must reflect the connection and transaction state then visible, including uncommitted DDL and its subsequent rollback. For a comparison involving `is__modules` or the `modules` row of `is__stats`, observe both results with the same registrations in place. SQLite can register a table-valued PRAGMA module the first time a statement refers to it. Preparing the reference statements before taking the two measurements gives a comparable registry.

## Cursor lifetime and errors

The module offers a full scan. Each cursor owns one backing statement on the calling connection. Every scan starts fresh. The cursor numbers its first available row 1 and increments the internal position for each subsequent row. For the other modules this position is the SQL `rowid`. In `is__main_sqlite_schema` and named catalog instances, the declared visible `rowid` is the underlying catalog entry’s integer rowid. Outer filtering and sorting retain the respective identifiers. A later scan can assign a different row to a given position when metadata changes. Two scans of the same shortcut, including both sides of a self-join, have independent positions.

An empty result completes successfully. When stepping the backing statement produces `SQLITE_ROW`, the cursor exposes the row. `SQLITE_DONE` marks end-of-scan. In both cases `xFilter` or `xNext` returns `SQLITE_OK`. A failure to prepare or step the backing query must surface as a SQLite error to the caller. The callback preserves the original error code during cleanup. An allocation failure returns `SQLITE_NOMEM`.

Restart finalizes the previous backing statement before preparing the next one on the same cursor. Closing the cursor, including early finalization by its caller, releases its statement and the cursor itself. A failing operation releases the resources it acquired. Closing one cursor leaves another active cursor usable. The C interfaces and ownership of borrowed values are defined in the [component decomposition](DECOMPOSITION.md).

## Acceptance

| Check | Observable result in the custom build |
| --- | --- |
| New connections and read-only use | Open two connections without setup SQL. On each, find every public module name, scan each shortcut, and verify that registration added zero catalog rows for them. Supplying an argument to a shortcut, each form of write, and `CREATE VIRTUAL TABLE alias USING is__functions` fail against the registered module. An ordinary stored table named `is__functions` still resolves normally. |
| Stored SQL | On reopened handles, compare each persistent view, trigger capture and manually attached in-memory companion view with the direct rows at both trust settings. Check the original configuration error and retry, and deny and restore a main catalog read through a stored view. |
| Catalog boundaries | In an otherwise empty main database, create `widget` with an autoincrement key and a unique text column, `sqliteXdemo`, one explicit index, one view, and one trigger. Add objects to `temp` and an attached database. The shortcut counts are 2 tables, 1 view, 1 index, and 1 trigger. The implicit index appears in the mixed catalog with `sql IS NULL`. A table created under a savepoint appears in a new scan and disappears after rollback. |
| Mixed catalog | Compare all five columns and the complete ordered result with the native query. On the shared fixture the explicit index sorts first and retains its catalog rowid under filtering, an outer sort, and a join. Verify that an internal automatic index with NULL SQL and the `sqlite_sequence` table appear in the mixed catalog and companion view. Observe the first registration attempt separately from the module inventory. |
| Catalog query arguments | Compare both forms with the native `sqlite_schema` query for `main`, a populated attachment and an attachment with spaces in its name. Verify bound arguments, all forms of the main default, a named instance's creation default and its per-query override, errors for invalid or missing schemas, and two interleaved cursors targeting different schemas. Check the single module registration, eponymous access with automatic activation disabled, and the companion view under both trust settings. |
| Module inventory | Compare the local instance and companion view with the complete native registry under both trust settings. Assert that an `is__*` entry appears in the view and that activation and the first scans add no registry entries. Check the custom alias and prefix. |
| Typed catalog helpers | Compare each helper with the matching catalog projection in main, temp, and an attachment. Check schema defaults and overrides, catalog rollback, both trust settings, and denied-read recovery. |
| Native inventory views | Compare the local instances and views with the normalized native PRAGMA results under both trust settings. Check the registry before and after the first scans, compile option pairs, function flag predicates, and live changes to databases, functions, and collations on separate connections. |
| Connection and build metadata | Attach a database and register a collation and two arities of one new function on only one connection. Compare each inventory with its reference on that handle. The new function appears twice in `is__functions` and adds one to `functions_distinct`. The second connection retains its own inventory. Raw entries `FLAG`, `EMPTY=`, and `OPT=a=b` map to `('FLAG','')`, `('EMPTY','')`, and `('OPT','a=b')` when present. |
| Schemas, affinities, and statistics | Compare the declared types, column order, storage classes, and plain scan order with the contracts above. `is__functions.narg = 1` matches a one-argument function and `is__functions.narg = '1'` does not. Give `main` and an attached database different header values and journal modes. All sixteen `is__stats` rows must match the reference on the active connection, including zero object counts on an empty main schema. |
| Multiple scans | Interleave two scans of `is__tables`, close one early, and continue the other. A self-join on `rowid` yields one matching pair per listed row. In the two-table fixture, filtering for `widget` retains row ID 2. A new full scan starts at row 1. Finalizing the caller's statements permits a normal connection close. |
| Error propagation | At the registration boundary, a controlled non-OK module registration result stops subsequent calls and reaches the dispatcher unchanged. A failed allocation returns `SQLITE_NOMEM`. If SQLite denies a backing catalog read or a backing step fails, the statement reports an error. After restoring access, a fresh scan returns the reference rows. |
