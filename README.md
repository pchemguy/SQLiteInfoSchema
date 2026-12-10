---
projects:
  - https://chatgpt.com/g/g-p-6a60b416edf081918615b69ac96e4304
  - https://chatgpt.com/g/g-p-6a660e31e55c8191805f7e5893694e70
urls:
---

# SQLite Info Schema

SQLite Info Schema is an [MIT-licensed](LICENSE) C extension that exposes SQLite metadata through SQL views. Use it to discover which functions a connection supports, list [extensions compiled into SQLite](#autoexts-optional), inspect the design of the main database, or find indexes that match a foreign key.

Load the extension at runtime or compile it into the SQLite library. By default, it attaches a private in-memory database named `information_schema` to each connection where it runs. The database-object views inspect `main`, even if you rename the attachment. They reflect schema changes visible in the caller's transaction.

The optional `autoexts` view describes the build. A separate build option lets you inspect [process variables and search paths](#environ-optional) and [identify the SQLite binary](#sqlite-binary-path) serving the connection.

> [!WARNING]
> Enabling binary path reporting also lets stored SQL read process variables, which may contain credentials. This repository's Windows extras wrapper enables both features. [Build settings and access implications](#enabling-process-environment-access)

[Quick start](#quick-start) · [Engine and connection metadata](#engine-and-connection-metadata) · [Compiled extensions](#autoexts-optional) · [Process environment](#environ-optional) · [SQLite binary path](#sqlite-binary-path) · [Database objects in main](#database-objects-in-main) · [Activation](#activation-and-configuration) · [DB Browser](#db-browser-for-sqlite) · [Architecture](#extension-architecture) · [Build and test](#building-embedding-and-testing) · [C source guide](#guide-to-srcinfoschemac)

## Quick start

Start a fresh SQLite shell with the default startup settings. A shell linked to an Info Schema build activates the views when it opens a connection. For a loadable build, run `.load ./infoschema` from the directory containing the extension. See [Building, embedding, and testing](#building-embedding-and-testing) for compiler commands.

```sql
SELECT name, narg
FROM information_schema.functions
WHERE name = 'substr'
ORDER BY narg;
```

On a standard build, the result includes `substr` with two arguments and with three. To see the attached information schema itself, run `PRAGMA database_list;`.

### Check optional features

Check the environment module and binary path function on the current connection without reading any environment values. This query works with custom attachment names and before manual activation.

```sql
SELECT
    EXISTS (
        SELECT 1 FROM pragma_module_list
        WHERE name = 'infoschema_environ'
    ) AS has_environ,
    EXISTS (
        SELECT 1 FROM pragma_function_list
        WHERE name = 'infoschema_sqlite_path' AND narg = 0
    ) AS has_sqlite_path;
```

| Current build and connection state | `has_environ` | `has_sqlite_path` |
| --- | ---: | ---: |
| Environment access omitted | 0 | 0 |
| Environment access enabled, before first activation | 0 | 1 |
| Environment access enabled, after activation or subsequent `DETACH` | 1 | 1 |

If `has_sqlite_path` is 1, run `SELECT infoschema_sqlite_path();` to identify the engine. Check `PRAGMA database_list;` for the attachment. [Availability after detachment](#what-survives-detach)

The [compiled extension list](#autoexts-optional) is independent of environment access. It has no module or function to probe. After activation with the default names, check for the view itself.

```sql
SELECT EXISTS (
    SELECT 1 FROM information_schema.sqlite_schema
    WHERE type = 'view' AND name = 'autoexts'
) AS has_autoexts;
```

A result of 1 means the view exists, even if its list is empty. After `isa('meta', '_info')` on a fresh connection with startup activation suppressed, use `meta.sqlite_schema` and `name = 'autoexts_info'`.

### Find an index for a foreign key

In a fresh in-memory database with the default attachment, create two tables and inspect the child key.

```sql
CREATE TABLE parent(id INTEGER PRIMARY KEY);
CREATE TABLE child(parent_id INTEGER REFERENCES parent(id));

SELECT src_table, src_cols, candidate_index
FROM information_schema.fkey_src_indexes;
```

| src_table | src_cols | candidate_index |
| --- | --- | --- |
| child | `["parent_id"]` | NULL |

```sql
CREATE INDEX child_parent ON child(parent_id);

SELECT src_table, src_cols, candidate_index
FROM information_schema.fkey_src_indexes;
```

The same row now reports `child_parent`. The new index appears on the next scan without refreshing the attachment.

For a larger example, launch an FTS5-enabled shell from the repository root, open a fresh scratch database and run `.read docs/ai-logs/test-schema/schema.sql`. The pictures-and-collections schema includes generated columns, a view with an `INSTEAD OF DELETE` trigger, composite keys, and an FTS5 table. Its object definitions are sufficient for exploring the inventories. [Test database schema](docs/ai-logs/test-schema/schema.sql)

## View reference

Query a view as `information_schema.<view>` with the default settings or `meta.<view>_info` after fresh activation with `isa('meta', '_info')`. Except for `autoexts`, each view reads a fixed eponymous virtual table, `infoschema_<view>`, which you can also query directly.

The [reference information schema](docs/ai-logs/reflection/info_schema_fixed_sqlite.sql) shows the 18 queries behind the SQL-backed helpers. The optional `autoexts` view reads a list assembled at build time. Run the script only in a scratch database. It drops and recreates demo views such as `main.tables__demo`. The extension creates its own views during activation. The optional `environ` view reads native process data and has no standalone SQL equivalent. The native `sqlite_path` measurement also exists only in the extension.

### Engine and connection metadata

#### `compile_options`

**Columns**  `name, value`. One row per compile option reported by the running SQLite library, ordered by name. An option such as `MAX_COLUMN=2000` yields the name `MAX_COLUMN` and the text value `2000`. A flag without an equals sign has a NULL value. The split occurs at the first equals sign.

#### `pragmas`

**Columns**  `name`. One row per PRAGMA name reported by this build, ordered by name. Use the view to discover which PRAGMAs are available before querying their values.

#### `modules`

**Columns**  `name`. One row per registered virtual-table module, ordered by name. The case-sensitive filter excludes names matching `pragma_*`. Registered `infoschema_*` helpers appear here, including `infoschema_environ` when enabled. Use the [registration check](#check-optional-features) to verify availability on this connection.

#### `autoexts` (optional)

**Available since 0.6.0.** Activation creates this view only when `SQLITE_AUTOEXT_LIST` was visible while compiling `infoschema.c`. The [bundled build](#bundled-sqlite-core) generates the list. The [standalone loadable commands](#loadable-extension) omit it, even if the host SQLite includes the built-ins below.

**Columns**  `name`. One row per distinct extension name, ordered by name. The view combines the generated dispatcher list with eight SQLite built-ins when their respective `SQLITE_ENABLE_*` macros are defined. For example, `SQLITE_ENABLE_COMPRESS` contributes `compress`. A bundled build that dispatches Info Schema itself includes `infoschema`.

```sql
SELECT name FROM information_schema.autoexts;
```

The built-in names are `fts3`, `fts5`, `icu`, `rtree`, `dbpage_vtab`, `dbstat_vtab`, `stmtvtab` and `bytecode_vtab`. Each uses the lowercase suffix of its build flag.

The list describes the compiled build. It does not track successful calls, later `sqlite3_auto_extension()` registrations or extensions loaded at runtime. After fresh activation with `isa('meta', '_info')`, query `meta.autoexts_info`.

#### `functions`

**Columns**  `name, builtin, type, enc, narg, flags`. One row per function signature reported on this connection, ordered by `builtin, name, narg`. A name can occur several times. `builtin` distinguishes built-ins (1) from application or extension registrations (0). `type` identifies scalar (`s`), aggregate (`a`), or window (`w`) functions. `enc` is the preferred text encoding, `narg` is the argument count (−1 for variable arity), and `flags` is SQLite's function-property bitmask. Enabled builds list `infoschema_sqlite_path` as an innocuous scalar with zero arguments.

#### `collations`

**Columns**  `name`. One row per collation registered on this connection, ordered by name. An application-defined collation appears alongside names such as `BINARY` and `NOCASE`.

#### `databases`

**Columns**  `seq, name, file`. One row per database listed on this connection, ordered by SQLite's sequence number `seq`. `name` is the schema name used in SQL. `file` is the filename, which can be empty for an in-memory database. This inventory includes the information-schema attachment itself.

#### `environ` (optional)

**Columns**  `name, value` (both TEXT). Each scan takes a fresh snapshot of the host process environment and returns one row per named entry in unspecified order. The helper is `infoschema_environ`. Fresh activation with `isa('meta', '_info')` creates `meta.environ_info`. See the [build switch and access warning](#enabling-process-environment-access).

The separator is `;` on Windows and `:` elsewhere. If the value contains no separator, you get the original text, including an empty string, quotes or equals signs. Otherwise you get JSON text representing an array of strings. This rule applies to every variable. For example, on Linux `https://example.org` becomes `["https","//example.org"]`.

- The formatter splits at every separator, even inside quotes. It preserves order and duplicates and discards empty or space-only fields, including quoted blanks. Zero surviving fields yield `[]` and one still yields an array.
- A pair of outer double quotes delimits one string. Spaces outside that pair drop out. Spaces inside it and in nonempty unquoted paths remain. An embedded quote preceded by a backslash counts as already escaped. Other embedded quotes are escaped once. It encodes literal backslashes and control characters for JSON.

On Windows, `"C:\Program Files\bin";;  ;D:\tools;` becomes `["C:\\Program Files\\bin","D:\\tools"]`. The conversion is intended for inspecting path lists and can lose information in other values.

To try both queries, start the host with `INFOSCHEMA_DEMO` set to `"one two";;three` on Windows or `"one two"::three` elsewhere. The first query returns `["one two","three"]`. The second returns one row per path, with positions starting at zero. Use `json_each` when you expect a list.

```sql
SELECT value FROM information_schema.environ WHERE name = 'INFOSCHEMA_DEMO';

SELECT part.key, part.value
FROM information_schema.environ AS e, json_each(e.value) AS part
WHERE e.name = 'INFOSCHEMA_DEMO'
ORDER BY part.key;
```

#### `stats`

**Columns**  `name, value`. One row per measurement. `value` retains its SQLite storage class, so version strings are text and counts are integers. The query emits library and PRAGMA values first, then connection counts, then counts by main-catalog object type.

| Metric name | Scope | Value |
| --- | --- | --- |
| `sqlite_version` | Library | SQLite version, text |
| `sqlite_path` (optional) | Library | [SQLite binary path](#sqlite-binary-path), a single TEXT value or NULL. The helper and view emit it second in a full scan. |
| `source_id` | Library | SQLite source identifier, text |
| `schema_version` | `main` | Schema change counter, integer |
| `application_id` | `main` | Application ID from the database header, integer |
| `user_version` | `main` | Application-managed version number, integer |
| `journal_mode` | `main` | Current journaling mode, text |
| `databases` | Connection | Number of databases in `pragma_database_list` |
| `functions_distinct` | Connection | Count of distinct function names across all overloads, including `infoschema_sqlite_path` when enabled |
| `collations` | Connection | Count of registered collations |
| `modules` | Connection | Count of modules after the same `pragma_*` exclusion as the `modules` view, including any registered Info Schema helpers |
| `pragmas` | Library | Number of names in `pragma_pragma_list` |
| `compile_options` | Library | Number of reported compile options |
| `tables`, `indexes`, `views`, `triggers` | `main` | Count of catalog entries of each type, including SQLite-created entries. Only types present have a row. The views in the attached information schema do not count toward `main`. |

#### SQLite binary path

Info Schema 0.5.0 adds `infoschema_sqlite_path()` when [environment access](#enabling-process-environment-access) is enabled. The zero-argument function works as soon as the extension initializes. The second query requires the default attachment.

```sql
SELECT infoschema_sqlite_path();
SELECT value FROM information_schema.stats WHERE name = 'sqlite_path';
```

| How the client uses SQLite | Example result |
| --- | --- |
| Windows application loading a DLL | `C:\Apps\Client\sqlite3.dll` |
| Shell with SQLite compiled into the executable | `./sqlite3` |
| Linux application using a shared library | `/usr/lib/x86_64-linux-gnu/libsqlite3.so.0` |
| Python with SQLite compiled into its database module | `/opt/python/lib/_sqlite3.so` |

The result is a single TEXT value identifying the binary that contains SQLite. Even when you load Info Schema separately, the path identifies the host engine. It retains the loader's spelling and may be relative.

If lookup fails, the function returns SQL NULL and the `sqlite_path` row remains present with a NULL value. If the build omits the feature, the function call fails with `no such function` and the query against an active `stats` view returns no rows.

### Database objects in main

These views describe objects in `main.sqlite_schema`. Catalog lookups target `main` even when `temp` contains a table, view, or index with the same name. The two `_nosqlite` views filter SQLite-reserved names. The other object inventories retain matching catalog entries.

#### `main_schema`

**Columns**  `type, name, tbl_name, sql`. One row per entry in `main.sqlite_schema`, ordered by `type, tbl_name, name`. `name` identifies the object. For an index or trigger, `tbl_name` identifies its owning table or view. `sql` holds the catalog's definition and can be NULL for an automatic index.

#### `tables`

**Columns**  `tbl_name, type, ncol, wr, strict, sql`. One row per main table with a catalog entry, ordered by `type, tbl_name`. `type` distinguishes ordinary (`table`), virtual (`virtual`), and shadow (`shadow`) tables. `ncol` includes generated and hidden columns. `wr` is 1 for `WITHOUT ROWID` and `strict` is 1 for a `STRICT` table. `sql` gives the table definition.

#### `tables_nosqlite`

Same columns and ordering as [tables](#tables). Excludes table names matching the case-sensitive SQLite pattern `GLOB 'sqlite_*'`. A shadow table whose name falls outside that pattern is still included.

#### `tables_columns`

**Columns**  `tbl_name, cid, name, type, notnull, dflt_value, pk, hidden`. One row per main table column. `cid` is its zero-based position, `type` is its declared type, `"notnull"` is the NOT NULL flag, and `dflt_value` is the default SQL expression or NULL. `pk` is the one-based position in the primary key, or 0 for other columns.

`hidden` describes the column kind. Its values are `normal` for an ordinary column, `hidden` for a hidden virtual-table column, `dynamic` for a VIRTUAL generated column, and `stored` for a STORED generated column. This view has no defined row order. To inspect the two generated columns in the [test schema](docs/ai-logs/test-schema/schema.sql), run the following query.

```sql
SELECT tbl_name, cid, name, hidden
FROM information_schema.tables_columns
WHERE tbl_name = 'pictures' AND hidden IN ('dynamic', 'stored')
ORDER BY tbl_name, cid;
```

The `ascii_id` column is `dynamic` and `path` is `stored`.

#### `views`

**Columns**  `tbl_name, type, ncol, wr, strict, sql`. One row per view in `main`, ordered by `type, tbl_name`. `tbl_name` is the view name, `type` is `view`, `ncol` is its column count, and `sql` is the view definition. `wr` and `strict` are NULL.

#### `views_columns`

**Columns**  `tbl_name, cid, name, type, notnull, dflt_value, pk, hidden`. One row per main view column, using the same column layout as [tables_columns](#tables_columns). `tbl_name` identifies the view, and `type` is the declared type SQLite reports, which can be empty for an expression. `notnull`, `pk`, and `hidden` are NULL. Use `ORDER BY tbl_name, cid` for declaration order.

#### `triggers`

**Columns**  `name, tbl_name, sql`. One row per main trigger, ordered by `tbl_name, name`. `tbl_name` identifies the table or view on which it fires. For example, the test schema's `collection_picture_paths__delete` trigger belongs to the `collection_picture_paths` view.

#### `indexes`

**Columns**  `tbl_name, name, unique, origin, partial, columns, desc, coll, sql`. One row per index reported for a main table, ordered by table and index name. `"unique"` and `partial` are 0/1 flags. `origin` identifies a `CREATE INDEX` statement (`c`), a `UNIQUE` constraint (`u`), or a primary key (`pk`).

`columns`, `"desc"`, and `coll` contain JSON arrays in **index key order**. At the same position in the three arrays you get the column name (JSON `null` for an expression), its sort direction (0 ascending, 1 descending), and its collation. Auxiliary columns are excluded. `sql` contains the index definition when present in the catalog and is NULL for an automatic index.

#### `indexes_nosqlite`

Same columns and ordering as [indexes](#indexes). Excludes index names matching `GLOB 'sqlite_*'`, including names such as `sqlite_autoindex_item_1`.

#### `fkeys`

**Columns**  `src_table, src_cols, dst_table, dst_cols, on_update, on_delete, fk_id`. One row per foreign key declared on a main table, ordered by source table and destination table. The JSON arrays `src_cols` and `dst_cols` pair child and parent columns by position in the declaration, including composite keys. A destination element is JSON `null` when the declaration omits the parent column name. `on_update` and `on_delete` report the declared actions. `fk_id` distinguishes constraints on the same source table.

#### `fkey_src_indexes`

**Columns**  `src_table, src_cols, candidate_index, index_columns`. For each foreign key, lists indexes on the child table whose leading column names match `src_cols` in order. `index_columns` contains the candidate's full key as a JSON array, so it can include trailing columns. Several candidates yield several rows. When none matches, the foreign key still appears with both index fields NULL. The view orders by source table, candidate index name, and source columns. Candidate status describes a column-prefix match. Use the [indexes](#indexes) view to inspect a candidate's collation and partial predicate.

A NULL candidate can still mean a fast lookup. For example, a child key declared as an `INTEGER PRIMARY KEY` that aliases the rowid needs no separate index. Check the lookup with `EXPLAIN QUERY PLAN`.

## Activation and configuration

### `isa(schema, suffix)`

Call `SELECT isa();` directly to activate the default attachment. `isa(schema)` chooses an attachment name, and `isa(schema, suffix)` also appends a suffix to each public view name. A successful call returns one row containing SQL NULL.

| Connection state | Result of calling `isa` |
| --- | --- |
| Fresh activation | Attach a private in-memory database and create the views. Omitted, NULL, or empty arguments independently select `information_schema` and the empty suffix. |
| Previously activated name is still attached | A call with zero, one, or two arguments succeeds immediately. The current attachment and names stay in use. |
| Previously activated schema has been detached | Resolve both arguments afresh. `isa()` creates `information_schema` with unsuffixed names, even if startup environment variables still specify custom names. |
| Fresh target name is already occupied | Activation fails and preserves the existing database. Choose a free name to retry. |

Names are unquoted ASCII identifiers. A schema name has 1–18 characters from `A–Z`, `a–z`, `0–9`, and underscore. The first character must be a letter or underscore, and the complete name must pass SQLite's keyword check. A suffix allows the same characters in any position, up to six characters. For example, `isa('meta', '_info')` creates `meta.tables_info`. The corresponding helper is always `infoschema_tables`.

Starting with the **default attachment already active**, run this sequence outside a transaction.

```sql
DETACH information_schema;
SELECT isa('meta', '_info');
SELECT name FROM meta.databases_info ORDER BY seq;
DETACH meta;
SELECT isa();
SELECT name FROM information_schema.databases ORDER BY seq;
```

### What survives `DETACH`?

`DETACH` removes the public views. The connection keeps its registered functions and modules. This table assumes a build with environment access enabled. To observe the state before first activation, suppress [automatic activation](#startup-settings).

| Interface | Before first activation | Active | After `DETACH` |
| --- | --- | --- | --- |
| `isa()` | Activates | No-op | Activates with fresh defaults |
| `infoschema_sqlite_path()` | Available | Available | Available |
| Public views | Absent | Available | Absent |
| Self-contained helpers, including `infoschema_stats` and `infoschema_environ` | Absent | Available | Available |
| Helpers that read companion views | Absent | Available | Registered, but scans fail |

The seven dependent helpers are `infoschema_tables_nosqlite`, `infoschema_tables_columns`, `infoschema_views_columns`, `infoschema_indexes`, `infoschema_indexes_nosqlite`, `infoschema_fkeys` and `infoschema_fkey_src_indexes`. After detachment, scanning one of them reports a missing table. Call `isa()` with default or custom names to restore the views.

### Startup settings

Set startup variables before opening a bundled connection or loading the extension. These settings work even when the optional `environ` inventory is omitted. Automatic activation reads the two naming variables independently and applies the same validation as `isa`. Invalid names fail initialization. Explicit calls to `isa` ignore the environment and use their SQL arguments and defaults.

| `SQLITE_INFOSCHEMA_NAME` | `SQLITE_INFOSCHEMA_SUFFIX` | Example public view |
| --- | --- | --- |
| Unset or empty | Unset or empty | `information_schema.tables` |
| `meta` | Unset or empty | `meta.tables` |
| Unset or empty | `_info` | `information_schema.tables_info` |
| `meta` | `_info` | `meta.tables_info` |

At runtime, an unset or empty `SQLITE_OMIT_INFOSCHEMA_AUTOACTIVATE`, or the exact string `0`, allows automatic activation. Every other value, including `1`, `00`, and `false`, suppresses startup activation and skips both naming variables. The connection can then call `SELECT isa('meta', '_info');` directly.

At compile time, **defining** `SQLITE_OMIT_INFOSCHEMA_AUTOACTIVATE` suppresses automatic activation for that build, even if defined as `0`. The SQL activation function remains available.

### Transactions

The loadable extension and other builds using only SQLite's public API require autocommit for a **fresh** activation. Finish the caller's transaction first. The amalgamated core can activate inside an open transaction or savepoint. It finishes the new attachment's private transaction separately, so rolling back caller edits leaves the views usable. An already-active connection accepts a repeated `isa()` in either build mode.

### DB Browser for SQLite

To check which SQLite library a GUI actually loaded, run the [registration check](#check-optional-features) in its SQL editor. If `has_sqlite_path` is 1, run this query on the same connection.

```sql
SELECT sqlite_version(), infoschema_sqlite_path();
```

[Linux checks with DB Browser 3.13.1 and SQLiteStudio / Letos 4.0.4](docs/dev/features/011_a05e84f-sqlite-path/4.2.md) confirmed SQL access to the path and attached views in both clients. A client's database tree may omit attachments that its SQL editor can query.

**“No database file opened” when creating an in-memory table.** In affected builds, **File → New In-Memory Database** could leave the table dialog's schema selector empty. Creating `q` then generated `CREATE TABLE ""."q"` and failed. DB Browser first probes the database on a temporary read-only connection. Failure to activate there can prevent the editor from opening the database at all. Use a DB Browser build linked to the corrected SQLite core. It opens the companion database with `mode=memory&cache=private`, enabling URI processing for that attachment and then restoring the original flags. The probe retains its original access to `main`. Reopen an in-memory database and create `q` with `Field1 INTEGER` to verify the dialog targets `main`. [Original attachment fix](https://github.com/pchemguy/SQLiteInfoSchemaV1/commit/c7fe8a9a1911ddf5540b549d8f00a1bf2490c8f2)

**GUI detach crash in DB Browser 3.13.1.** With a table in `main`, open an `information_schema` view in **Browse Data**, then choose **Detach Database**. The detach succeeds, but the refresh looks up saved table settings for the missing schema and throws `std::out_of_range`. On 3.13.1, run `DETACH DATABASE information_schema;` in **Execute SQL** instead. GUI detach worked in the tested **3.13.99 nightly**. For source builds, include the fix that makes `getTableByName()` return an empty result for a missing schema. [Upstream fix](https://github.com/sqlitebrowser/sqlitebrowser/commit/37dcb65c7845f32f9e13bb949c0248e6bea5de7f)

**Manual activation in Execute SQL.** DB Browser can wrap an editor query in a savepoint and fetch its result again with `LIMIT 50 OFFSET 0`. Earlier implementations could lose the newly created views when the caller reverted pending edits. With the corrected amalgamated core, execute `DETACH information_schema;` and `SELECT isa();` as separate statements. Fetch the single NULL result (it can look blank), then run `PRAGMA database_list;` to confirm the attachment. **Database Structure → F5** refreshes a stale tree in DB Browser 3.13.1. **Revert Changes** rolls back outstanding edits to `main` while preserving the attached views. [Original savepoint fix](https://github.com/pchemguy/SQLiteInfoSchemaV1/commit/0c4025f3d524aa3ca0275d1747cf5d1ca737e8f3)

## Extension architecture

Consider a scan of `meta.tables_columns_info` after `isa('meta', '_info')` activates the connection.

1. The public view `meta.tables_columns_info` selects from `infoschema_tables_columns`. This fixed-name, eponymous-only virtual table is available directly after registration. Both interfaces return the same columns and values.
2. SQLite opens a cursor on the shared virtual-table implementation. When the scan starts, the helper prepares its complete inventory SELECT on the caller's connection. For this inventory the SELECT reads the companion view `meta.tables_info`. That view supplies the names of tables in `main`.
3. For each table name the SELECT calls `pragma_table_xinfo(t.tbl_name, 'main')`. The second argument fixes the inspected database even when a TEMP table has the same name. The cursor steps its statement and returns SQLite values, preserving integers, text and NULLs. A second cursor owns a separate statement.

The helper executes its SELECT on the connection, which lets an attached view expose `main` metadata. `infoBestIndex()` offers a full scan for each inventory. SQLite applies caller predicates to the rows it receives. Each helper declares itself `SQLITE_VTAB_INNOCUOUS` for use by views with `trusted_schema=OFF`. The scalar `isa` function changes connection state and is registered `SQLITE_DIRECTONLY`.

**How `autoexts` is built.** Suppose the dispatcher initializes CSV and Info Schema. The [Tcl generator](tool/patch_sqlite_misc_autoext.tcl) writes these fragments to `misc_ext_init.c` using the same guards as the initializer calls. An undefined guard contributes an empty string.

```c
#ifdef SQLITE_ENABLE_CSV
# define SQLITE_AUTOEXT_ITEM_CSV "\"csv\","
#else
# define SQLITE_AUTOEXT_ITEM_CSV ""
#endif
#ifdef SQLITE_ENABLE_INFOSCHEMA
# define SQLITE_AUTOEXT_ITEM_INFOSCHEMA "\"infoschema\","
#else
# define SQLITE_AUTOEXT_ITEM_INFOSCHEMA ""
#endif

#define SQLITE_AUTOEXT_LIST \
    SQLITE_AUTOEXT_ITEM_CSV \
    SQLITE_AUTOEXT_ITEM_INFOSCHEMA
```

In [`infoschema.c`](src/infoschema.c), `IS_AUTOEXT_JSON` appends the selected [built-ins](#autoexts-optional) to `SQLITE_AUTOEXT_LIST` and adds the brackets. If only `SQLITE_ENABLE_FTS5` is defined among the eight built-in guards, the expanded C string looks like this (empty strings omitted).

```c
"[" "\"csv\"," "\"infoschema\"," "\"fts5\"," "]"
```

The compiler concatenates the strings. With default names, activation creates this view.

```sql
CREATE VIEW information_schema.autoexts AS
SELECT DISTINCT value AS name
FROM json_each('["csv","infoschema","fts5",]')
ORDER BY name;
```

SQLite accepts the trailing comma in the JSON5 array. The view returns `csv`, `fts5`, then `infoschema` without an `infoschema_autoexts` helper. Detaching and reactivating can change the public name while the list stays fixed.

The optional `environ` helper takes a snapshot at the start of each scan. On Windows it reads the environment block with `GetEnvironmentStringsW()` and converts UTF-16 to UTF-8. On macOS it copies the vector from `*_NSGetEnviron()`. On other POSIX systems it copies `environ`. Each cursor owns its snapshot until the next scan or close. On POSIX, coordinate writes with capture. Once capture finishes, an existing scan keeps its original rows and a new scan sees completed changes.

The path function identifies the engine by an address inside it. A loadable extension saves the host SQLite API table address (`pApi`) for each registration. A bundled build uses a private static object compiled into the same binary as SQLite. Windows resolves the address with `GetModuleHandleExW` and converts the `GetModuleFileNameW` result to UTF-8. Linux, macOS and supported BSD systems use `dladdr`. The function preserves the loader's spelling, including symlink names, and returns NULL on unsupported systems. Environment list formatting never applies to the result.

SQLite owns the activation record for each connection. It remembers the last successfully activated schema, its suffix, and how many modules have been registered. Modules survive `DETACH`. A fresh activation creates views under the new names, and dependent scans resolve those names using the connection's updated record.

## Building, embedding, and testing

**Requirements.** Use SQLite 3.44 or later for the headers and runtime, with virtual tables, the reference PRAGMAs, and JSON support. The index and foreign-key queries use ordered JSON aggregates. Releases distribute the single source file `infoschema.c` and `infoschema.c.sha256`. The source archive includes the build scripts and tests. [Releases](https://github.com/pchemguy/SQLiteInfoSchema/releases)

### Enabling process environment access

In [`infoschema.c`](src/infoschema.c), an undefined `SQLITE_ENABLE_ENVIRON` or a value of `0` omits the `environ` helper and view, the `infoschema_sqlite_path()` function and the `sqlite_path` measurement. Any nonzero integer includes all four. The [Windows wrapper in this repository](#bundled-sqlite-core) enables the feature explicitly. Setting an environment variable when launching an already compiled application cannot add or remove the module.

**Enable this only for trusted workloads.** The helper uses `SQLITE_VTAB_INNOCUOUS` so stored views and triggers can read process variables even with `trusted_schema=OFF`. Those variables may contain passwords or tokens. The path function uses `SQLITE_INNOCUOUS`, so stored SQL can also read the engine path. Suppressing automatic activation delays module registration only. Detaching the schema leaves both the registered helper and the scalar accessible.

### Loadable extension

From the repository root on Linux, with `sqlite3.h` and `sqlite3ext.h` in the compiler's include path, build the shared library.

```sh
cc -std=c11 -O2 -fPIC -shared src/infoschema.c -o infoschema.so
```

On Windows, build the DLL from an MSVC developer command prompt.

```bat
cl /nologo /std:c11 /O2 /LD src\infoschema.c /link /OUT:infoschema.dll
```

Both commands above omit environment access and binary path reporting. To include both, add `-DSQLITE_ENABLE_ENVIRON=1` to the `cc` command or `/DSQLITE_ENABLE_ENVIRON=1` before `/link` in the `cl` command. For a custom SQLite core, apply the definition when compiling the amalgamation containing `infoschema.c`. On Linux, append `-ldl` if the linker requires it for `dladdr`. When embedding in a custom translation unit, ensure `_GNU_SOURCE` is defined before the first system header on glibc.

Supply a header directory with `-I` or `/I` as needed. For a standalone source download, use its local path in place of `src/infoschema.c`. Load the resulting library into an SQLite shell that supports extension loading using `.load ./infoschema`. The [quick-start query](#quick-start) verifies the public SQL interface.

### Bundled SQLite core

The project baseline is **SQLiteExtensionTemplate**. Its Alphabet example illustrates the C initializer, per-connection dispatcher, build hook, and Python test setup used here. Info Schema provides its own source, SQL interface and test fixture. [SQLiteExtensionTemplate](https://github.com/pchemguy/SQLiteExtensionTemplate)

The [Windows hook](sqlite_ext_infoschema.bat) stages `infoschema.c`, runs the [dispatcher generator](tool/patch_sqlite_misc_autoext.tcl) and bundles the source into the amalgamation. On a cache miss it downloads the file from `main`. When testing local changes or reproducing a release, compare `out\cache\SQLiteInfoSchema\src\infoschema.c` with the intended source before building.

**Custom amalgamations.** The supplied harnesses handle these steps. To integrate Info Schema into your own build, reproduce them in this order.

1. Copy `infoschema.c` to a clean staging directory. From that directory, run `tclsh path/to/patch_sqlite_misc_autoext.tcl infoschema.c`. Include any other staged extensions as additional arguments. The generator patches the copies in place and writes `misc_ext_init.c`. Later calls in the same directory retain previous registrations.
2. For the supplied staging process, run [`tclsh path/to/bundle_extra_src.tcl infoschema.c`](tool/bundle_extra_src.tcl) to inline local dependencies. Place `misc_ext_init.c` before `infoschema.c` in the same amalgamation. This makes the generated `SQLITE_AUTOEXT_LIST` macro visible to Info Schema. Compiling the files separately omits `autoexts` unless you provide the macro separately.
3. Compile the amalgamation with `-DSQLITE_EXTRA_AUTOEXT=sqlite3ExtraAutoExtInit` to run the dispatcher on every new connection. Add `-DSQLITE_ENABLE_INFOSCHEMA` so the dispatcher calls `sqlite3InfoschemaInit(sqlite3 *)`. The supplied drivers set both definitions when bundling Info Schema.

In a build with compile-option diagnostics, the following query should return 1. It checks whether SQLite has an extra initialization hook. Use the [quick start](#quick-start) to verify Info Schema itself and the [view check](#check-optional-features) to verify the registry.

```sql
SELECT sqlite_compileoption_used('EXTRA_AUTOEXT') AS dispatcher;
```

**Dispatcher registry.** `SQLITE_AUTOEXT_LIST` supplies comma-terminated JSON strings for dispatched extensions. In `infoschema.c`, `IS_AUTOEXT_JSON` appends the enabled built-ins and supplies the brackets. SQLite accepts the trailing comma. The dispatcher makes no additional calls for built-ins.

The registry tests each guard with `#ifdef`. For example, defining `SQLITE_ENABLE_CSV=0` still selects `csv`. Leave the macro undefined to omit its entry. With no selected entries the array is `[]` and the view returns zero rows. With no `SQLITE_AUTOEXT_LIST` definition the view is absent.

> [!IMPORTANT]
> When upgrading, use matching copies of `infoschema.c` and the generator. Refresh the cached source and regenerate `misc_ext_init.c` in a clean staging directory. Mixing the earlier complete-array macro with the current code can produce nested arrays or a `malformed JSON` error when querying `autoexts`.

**Windows builds in this repository.** The [current wrapper](sqlite_msbuild_extra.bat) sets `USE_EXTRAS=1`, `SQLITE_ENABLE_INFOSCHEMA=1` and `SQLITE_ENABLE_ENVIRON=1` before calling [the driver](sqlite_msbuild.bat). The wrapper overrides values inherited from the command prompt. To keep its other settings and omit both environment and binary path access, change its `SQLITE_ENABLE_ENVIRON` assignment to `0` or run these commands from the repository root in an MSVC developer command prompt.

```bat
set "USE_ICU=0"
set "USE_ZLIB=0"
set "SQLITE_EXTRA=0"
set "USE_EXTRAS=1"
set "USE_TEST=0"
set "SQLITE_ENABLE_INFOSCHEMA=1"
set "SQLITE_ENABLE_ENVIRON=0"
call sqlite_msbuild.bat
```

The hook skips Info Schema when `SQLITE_ENABLE_INFOSCHEMA=0`. Otherwise, it adds `-DSQLITE_ENABLE_ENVIRON` only for the exact batch value `1`. For example, a batch value of `2` leaves the feature out, while a direct compiler definition of `-DSQLITE_ENABLE_ENVIRON=2` enables it.

**Compatibility with earlier builds**

| Version or setting | What to expect |
| --- | --- |
| 0.4.0 | With environment access enabled, the registration check returns `1, 0` after activation. The [wrapper](https://github.com/pchemguy/SQLiteInfoSchema/blob/v0.4.0/sqlite_msbuild_extra.bat) and [hook](https://github.com/pchemguy/SQLiteInfoSchema/blob/v0.4.0/sqlite_ext_infoschema.bat) predate the batch switch. Add `-DSQLITE_ENABLE_ENVIRON=1` to the hook's `OPT_XTRA` alongside `-DSQLITE_ENABLE_INFOSCHEMA` to include the inventory. |
| 0.5.0 | The same option adds binary path reporting. This release has no `autoexts` view. |
| 0.6.0 | The [registry](#autoexts-optional) is available with the generated list, independently of environment access. |
| Legacy startup scripts | Replace `OMIT_INFOSCHEMA_AUTOACTIVATE` with [`SQLITE_OMIT_INFOSCHEMA_AUTOACTIVATE`](#startup-settings). |

**Build defaults.** The [SQLite-ICU-MinGW harness](https://github.com/pchemguy/SQLite-ICU-MinGW/tree/master/Current) maintains its own drivers and hooks. These defaults assume current sources and matching generators. [Check the optional features](#check-optional-features) after activation to confirm what a particular build includes.

| Build route | Info Schema | `autoexts` | Environment and binary path |
| --- | --- | --- | --- |
| [Loadable commands above](#loadable-extension) | Loaded explicitly | Absent | Omitted unless enabled at compilation |
| Local [MSVC extras wrapper](sqlite_msbuild_extra.bat) | Bundled | Present | Both enabled |
| External [MSVC driver](https://github.com/pchemguy/SQLite-ICU-MinGW/tree/master/Current/MSVC) | Enabled by default with project hooks | Present with Info Schema | The [full MSVC launcher](https://github.com/pchemguy/SQLite-ICU-MinGW/blob/master/Current/MSVC/sqlite_msbuild_bare_icu_ext_extra.bat) forces both on. When calling the driver directly, the [hook](https://github.com/pchemguy/SQLite-ICU-MinGW/blob/master/Current/MSVC/sqlite_ext_infoschema.bat) enables them only for `SQLITE_ENABLE_ENVIRON=1`. |
| External [GCC driver](https://github.com/pchemguy/SQLite-ICU-MinGW/tree/master/Current/GCC) | Included in the default `full` preset | Present in `full` | The [GCC hook](https://github.com/pchemguy/SQLite-ICU-MinGW/blob/master/Current/GCC/sqlite_ext_infoschema.sh) supplies no `SQLITE_ENABLE_ENVIRON` definition |

**GCC package check.** The [updated hook](https://github.com/pchemguy/SQLite-ICU-MinGW/pull/38) checks the default attachment before publishing the package. If an older checkout reports `no such table: funcs`, update the hook. The following query should return `1`.

```sql
SELECT EXISTS (
    SELECT 1 FROM information_schema.functions
    WHERE builtin = 1 AND name = 'abs' AND narg = 1
);
```

### Run the tests

Run `python -m pytest -q` from the repository root with pytest and an FTS5-enabled SQLite runtime. The same suite supports automatic and manual-only builds with or without environment access.

- **Loadable extension.** Use Python with a stock SQLite runtime that supports loading extensions. Set `INFOSCHEMA_EXTENSION` to the absolute path of the extension.
- **Bundled core.** Use Python linked against the custom SQLite library. Leave `INFOSCHEMA_EXTENSION` unset.

To identify the engine used by Python with an enabled bundled core, run this in the interpreter you use for pytest.

```python
import sqlite3
from contextlib import closing

with closing(sqlite3.connect(":memory:")) as db:
    print(db.execute("SELECT infoschema_sqlite_path()").fetchone()[0])
```

The [connection fixtures](infoschema/tests/conftest.py) clear inherited startup settings and check a fresh connection before calling `isa()`. Tests of startup behavior inspect the connection directly. For inventory tests, the fixture calls `isa()` when automatic activation was compiled out. A separate probe explicitly activates the schema before checking for `infoschema_environ`.

| Optional pytest setting | What it checks |
| --- | --- |
| `INFOSCHEMA_EXPECT_AUTOACTIVATE` | `1` requires automatic attachment on clean startup. Use `0` for a build compiled with `SQLITE_OMIT_INFOSCHEMA_AUTOACTIVATE`, even when the macro is defined as zero. |
| `INFOSCHEMA_EXPECT_ENVIRON` | `1` requires the environment module after activation. `0` requires its absence. |

Omit both settings to detect the build automatically. Set them explicitly when testing a build matrix so an unexpected configuration fails the run. These settings check the compiled library and do not change its behavior.

The [registry tests](infoschema/tests/test_autoexts.py) determine whether to expect `autoexts` independently of the views on the connection. For a bundled core, pytest checks `sqlite_compileoption_used('EXTRA_AUTOEXT=sqlite3ExtraAutoExtInit')`. When this returns 1, the view must exist and list `infoschema` and the supported built-ins reported by `PRAGMA compile_options`. The standard loadable build and a core that registers `sqlite3InfoschemaInit` directly must omit the view. Both checks run with `trusted_schema` off and on.

This check assumes the [supplied build conventions](#bundled-sqlite-core) and SQLite compile-option diagnostics. SQLite does not report `SQLITE_AUTOEXT_LIST` itself. With Tcl and a GCC-compatible C compiler on `PATH`, pytest also generates a dispatcher in a temporary directory and checks the bracketless entries and initializer calls for every subset of three test extensions.

The [environment tests](infoschema/tests/test_environ.py) use isolated processes with synthetic variables to exercise formatting, both trust settings, custom names, reactivation and interleaved scans.

The suite loads a local copy of the pictures-and-collections schema and compares SQL-backed helpers and public views with the canonical queries on the same connection at both `trusted_schema` settings. It checks the extra `sqlite_path` row separately before comparing the rest of `stats`. Independent assertions check the expected rows for cases such as same-named TEMP objects, expression indexes and composite foreign keys. [Reference information schema](docs/ai-logs/reflection/info_schema_fixed_sqlite.sql) · [Test database schema](docs/ai-logs/test-schema/schema.sql) · [Fixture used by pytest](infoschema/tests/schema.sql) · [SQL surface tests](infoschema/tests/test_sql_surface.py)

### How pytest identifies SQLite

The [engine identity test](infoschema/tests/test_sqlite_path.py) derives the expected SQLite file from `sys.executable`. In a virtual environment it uses the base Python installation. No path setting is needed.

| Python installation | Expected SQLite location |
| --- | --- |
| Windows Conda or Anaconda | `Library\bin\sqlite3.dll` under the directory containing `python.exe` |
| Windows CPython installer | `DLLs\sqlite3.dll` under the directory containing `python.exe` |
| Windows embeddable Python | `sqlite3.dll` beside `python.exe` |
| Linux Conda or standalone Python | `lib/libsqlite3.so.0` under the installation prefix, with multiarch, `lib64` and unversioned library layouts also supported |
| macOS Python with a bundled library | `lib/libsqlite3.0.dylib` or `lib/libsqlite3.dylib` under the installation prefix |

The test compares `infoschema_sqlite_path()` with the expected file. Symlinks to the same file pass. Loading a different library from another installation fails the check. For Python with `_sqlite3` built in and no separate library in those locations, the test expects the interpreter executable. It accepts a bare executable name when the loader returns one. The identity check skips if the feature is disabled or the installation layout is unrecognized.

## Guide to `src/infoschema.c`

The extension ships as [one C file](src/infoschema.c). Its embedded header pairs each helper-backed view with its column declaration and either a complete SQL query or a native module. The implementation below the header handles registration, naming and scans. Matching `SQLITE_ENABLE_ENVIRON` guards cover the native declarations, descriptor, callbacks and registration logic.

| To understand or change | Start here |
| --- | --- |
| An inventory's public name, columns, or query | `Inventory` and `inventories[]`. Each descriptor gives the fixed `moduleName`, virtual-table `tableDeclaration`, public `viewTemplate` and either a full `selectSql` or a `nativeModule`. |
| Dispatcher list | `IS_AUTOEXT_JSON` combines the generated entries with the guarded built-ins. `autoextView` holds the complete SQL. `createInventoryViews()` calls `createView()` for it separately from the helper descriptors. |
| The SQLite callback interface | The embedded header holds the callback prototypes, `infoModule` and the guarded `environModule`. Both modules use `infoConnect`, `infoBestIndex` and `infoDisconnect`. |
| Native environment scan | `environFilter()` replaces the snapshot using `captureEnvironment()`. `positionEnviron()` locates the name delimiter. `resultEnvironValue()` splits lists on `PATH_LIST_SEP`. `appendEnvironField()` handles blanks and outer quotes, and `appendEnvironString()` writes JSON escapes. `environClose()` frees the snapshot and cursor. |
| SQLite binary path | `infoschemaInit()` binds the engine address to `sqlitePathSql()`. The guarded declarations and implementation follow their `environ` counterparts. On Windows, see `resultWindowsPath()` and `resultPathUtf8()`. The `stats` descriptor guards only the extra `UNION ALL` term. |
| SQL scan lifetime | `infoConnect()` declares the columns and marks the helper innocuous. `infoOpen()` allocates an `InfoCursor`. `infoFilter()` calls `prepareInventory()` and starts the scan. `infoNext()` advances, `infoColumn()` forwards the value, and `infoClose()` finalizes the statement. |
| Public names and references to other views | `validateName()` checks identifier rules. `renderSql()` substitutes schema and suffix into view definitions and dependent SELECTs. `prepareInventory()` prepares independent SELECTs directly. |
| Activation and error recovery | `sqlite3_infoschema_init()` (loadable) and `sqlite3InfoschemaInit()` (core) both call `infoschemaInit()`. `autoactivate()` handles startup settings and `activateSql()` handles SQL arguments. `infoschemaInitActivate()` coordinates attachment, view creation, module registration and cleanup on failure. `finishAttachedSchema()` contains the amalgamation-specific transaction handling. |

**Extending the compiled extension list.** The registry is fixed at compilation, so its view can read the embedded array with `json_each` directly. This view needs neither an entry in `inventories[]` nor cursor callbacks. For a built-in that SQLite initializes itself, add a guarded string fragment next to `IS_AUTOEXT_FTS3` and include it in `IS_AUTOEXT_JSON`. Use an empty string when the guard is absent. Keep dispatcher entries in the generator. Update the [name list](#autoexts-optional) and [registry tests](infoschema/tests/test_autoexts.py), then check builds with and without the new guard.

### Adding or changing a SQL-backed helper and view

1. **Start with a runnable SQL definition.** Edit the [reference information schema](docs/ai-logs/reflection/info_schema_fixed_sqlite.sql) and exercise it against the [test database schema](docs/ai-logs/test-schema/schema.sql). Select concrete expected rows as well as examples that should be absent.
2. **Keep the full query together.** In the embedded header, use one descriptor for each inventory. Store complete SQL statements as adjacent C string literals, preserving SQL indentation and line breaks. Put the virtual-table column declaration next to the SELECT so names, order and value types can be reviewed together. SQL-backed inventories share one set of cursor callbacks.
3. **Distinguish a companion view from an inspected object.** Write companion references as `information_schema.<view>__demo` in the template. The renderer copies the SQL, pads a shorter schema on the left and a shorter suffix on the right, and replaces the fixed-width slots while scanning the original template. Genuine catalog references remain literal, for example `main.sqlite_schema` or the `'main'` argument of `pragma_index_xinfo`. This leaves joins, predicates and ordering visible in the SQL.
4. **Preserve the C layout.** Keep constants, SQL, file-scope typedefs, and standard module callback prototypes in the embedded header. Use one field per line and align designated initializers. Use one blank line between logical blocks within a function and two between function definitions. These conventions make the common callbacks and per-inventory differences easy to locate. [Contributor guidance](AGENTS.md)
5. **Verify both SQL interfaces.** Update this reference and the inventory names expected by the tests. Compare the public view and helper against the reference SELECT, then add a separate expected-result assertion for the behavior being introduced. The latter caught the case where a TEMP index supplied the wrong metadata to both copies of a query. [Inventory comparisons](infoschema/tests/test_inventories.py) · [Regression tests](infoschema/tests/test_sql_surface.py)

### Adding native functionality

1. **Choose the interface.** Use a native virtual table like `infoschema_environ` for a row set. Use a scalar like `infoschema_sqlite_path()` for one value. A scalar can also supply a measurement in the `stats` SELECT.
2. **Keep the build switch consistent.** Guard platform headers, declarations in the embedded header, implementation, registration and any SQL that calls the new code. Compile with the switch omitted, zero and nonzero.
3. **Define ownership and access.** The environment cursor owns a snapshot per scan. The path function borrows an address in the engine for the lifetime of its registration. Decide when the interface becomes available and whether stored SQL may use it with `trusted_schema=OFF` before marking it innocuous.
4. **Check the native result independently.** Keep the reference SQL runnable on stock SQLite. Test native data against controlled inputs or a known host image. For an extra measurement, verify its position and value before comparing the remaining rows with the reference. Check absence in disabled builds and behavior before activation and after `DETACH`.

[Project brief](docs/dev/PROJECT.md) · [Development workflow](SDD-MANAGER.md) · [AI-assisted development disclosure](AI_DISCLOSURE.md) · [License](LICENSE)
