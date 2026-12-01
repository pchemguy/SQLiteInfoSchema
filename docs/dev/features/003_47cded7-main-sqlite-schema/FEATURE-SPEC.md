# SQL contract for `main_sqlite_schema`

On a fresh connection to the enabled custom build, `SELECT * FROM main_sqlite_schema;` and `SELECT * FROM main_sqlite_schema();` both return the following native query’s result on that handle. The [approved brief](FEATURE.md) supplies the query. The [component design](FEATURE_DECOMPOSITION.md) assigns its implementation.

```sql
SELECT rowid, type, name, tbl_name, sql
FROM main.sqlite_schema
WHERE name NOT GLOB 'sqlite_*'
ORDER BY type, tbl_name, name;
```

## Columns and rows

| Position | Name | Declared type | Value |
| --- | --- | --- | --- |
| 1 | `rowid` | `INTEGER` | The integer rowid of this entry in `main.sqlite_schema` at the time of the scan. |
| 2 | `type` | `TEXT` | SQLite’s stored object type. |
| 3 | `name` | `TEXT` | The schema object’s name. The name predicate applies to this column for every object type. |
| 4 | `tbl_name` | `TEXT` | The table or view to which the schema entry belongs, as stored by SQLite. |
| 5 | `sql` | `TEXT` | SQLite’s stored creation SQL, including SQL `NULL` whenever the selected source value is null. |

All five columns are visible, in this order. A plain scan preserves every qualifying source row and sorts it by `type, tbl_name, name`. The catalog rowid remains attached to its entry in an outer filter, join or sort. It may have gaps and may decrease between consecutive results. An empty main catalog returns zero rows with the same five columns. SQL clients can filter and sort using the declared column affinities.

The sole membership predicate is the supplied `name NOT GLOB 'sqlite_*'`. The underscore in this pattern is literal. With SQLite’s built-in `glob`, `sqliteXdemo` is eligible, while `sqlite_sequence` and `sqlite_autoindex_widget_1` are excluded. Explicit indexes and triggers with qualifying names are included. Each scan uses the native query on the caller’s connection, including that connection’s transaction and rules for resolving SQL functions. Uncommitted main-schema DDL is visible on the writing handle and disappears after rollback. Objects belonging to `temp` and attached databases are outside the projection, including names also present in `main`.

## Connection and stored SQL

`infoschemaInit(db)` attempts to register `main_sqlite_schema` first on each handle. A failed first call returns its original SQLite result through the dispatcher and ends registration for that invocation. On success the released registrations follow in the order shown below.

```text
is_funcs, is_databases, is_colls, is_pragmas, is_mods, is_comps,
is_tables, is_views, is_indexes, is_triggers, is_stats
```

The feature contributes the single module name `main_sqlite_schema`. Other modules on the handle may come from SQLite or the application. Registration creates no stored schema row. It adds one registration to the inventory at equivalent connection state. The `module_count` row of `is_stats` follows that inventory. Its four object counts continue to use their existing catalog predicates.

The [released SQL contract](../../SPEC.md) applies to read-only use, ordinary object-name resolution, and errors. The new table is eponymous-only and takes zero arguments. Supplying an argument, attempting any write, or creating a virtual table using this module fails and preserves the application’s schema and data. A stored object called `main_sqlite_schema` follows ordinary SQLite name resolution. The new module has no `is_main_sqlite_schema` alias.

The shared constructor marks the module innocuous. A reopened persistent view, an executing persistent trigger, and an unqualified reference in a caller-created attached companion view can all read it with `trusted_schema` either off or on. The attached view still sees the reader’s `main`. A denied backing catalog read reaches direct and stored callers as an error. After access is restored, a fresh scan returns the current rows. The caller owns the connection, its attachments and its trust setting.

## Acceptance on the custom build

| Check | Evidence required |
| --- | --- |
| Registration and first failure | On two fresh handles verify availability, zero-argument syntax, absence of the new prefixed alias and empty application catalogs before any DDL. Capture actual registration calls in a native test. Match the first name and the released order above. Inject a distinct failure on call one and observe its result at the dispatcher with just one attempted name. Also retain later-call failure and successful registration checks. |
| Exact projection | Compare cursor column names, visible declarations, whole ordered tuples, and SQLite storage classes with the contract and native source. Exercise empty and populated catalogs in the shell and Python. On the [catalog fixture](../../../../infoschema/tests/catalog.sql), identify the explicit index’s actual catalog rowid. Verify it differs from its scan position and that qualified lookup by this value, an outer descending sort and a join to the native catalog identify the same object. |
| Membership, scope and transactions | Check the literal-underscore near miss, internal sequence and automatic index, and qualifying entries of each represented type. Compare main rows when identically named objects exist in three schemas, and before, during and after a main-schema savepoint. Keep the existing `is_indexes` row with null SQL and the four existing fixture counts. |
| Stored use and failures | Compare all five column values and their storage classes from the direct table, a reopened main view, a fired trigger’s captured rows, and a caller-created attached view at both trust settings. Take the native expectation after the fixture DDL. Check rejected operations, ordinary stored-name precedence, authorizer denial through direct and stored reads, and recovery after restoring access. |
| Existing interfaces | Re-run the released native, SQL, shell and documentation checks. Preserve the existing `is_*` names and their rowid, ordering, filtering, comparison and shadowing contracts. Check registry-dependent measurements with the same modules loaded on both sides. |

The intended additive release is v0.7.0. The SQL reference, public examples and release notes will identify `main_sqlite_schema` by its exact spelling.
