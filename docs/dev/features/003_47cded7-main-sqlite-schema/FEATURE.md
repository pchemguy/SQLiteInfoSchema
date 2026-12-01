# Main SQLite schema catalog

Expose the entries of the main database’s schema catalog through one read-only, eponymous-only virtual table named `main_sqlite_schema`. Every fresh connection to the custom build can run `SELECT * FROM main_sqlite_schema;`. A plain scan returns the same five columns, values and ordering as this query on that connection.

```sql
-- main_sqlite_schema
SELECT rowid, type, name, tbl_name, sql
FROM main.sqlite_schema
WHERE name NOT GLOB 'sqlite_*'
ORDER BY type, tbl_name, name;
```

The first visible column is the catalog entry’s own integer `rowid`. It keeps that value when results are sorted or filtered. The remaining columns expose SQLite’s stored object type, name, owning table name and creation SQL. For example, an explicit index may appear first in the result and have a larger rowid than the table it indexes.

The predicate applies to each object’s `name`. It excludes names beginning with the literal `sqlite_`, including `sqlite_sequence` and `sqlite_autoindex_…`, and includes a user object named `sqliteXsample`. Each scan sees the main database in the reader’s current transaction. A caller can use the table from a view in an attached database and still inspect `main`.

## Registration and compatibility

Register the single public spelling `main_sqlite_schema`, without an `is_` prefix. It is the **first** `sqlite3_create_module` call made by `infoschemaInit(db)` on each connection. The eleven `is_*` registrations follow in their existing relative order. Registration contributes a row to the module inventory. The table itself creates no entry in `main.sqlite_schema`.

The module follows the project’s zero-argument, read-only and stored-SQL contracts, including use from views and firing triggers at either `trusted_schema` setting. The existing `is_tables`, `is_views`, `is_indexes` and `is_triggers` continue to provide their own projections and filters. [Project SQL contract](../../SPEC.md)

## Acceptance

- Compare column names, rowids, values and plain scan order with the query above on the same connection. Cover an empty main database and a mix of tables, views, indexes and triggers, including internal names and a catalog rowid that differs from its scan position.
- Put objects in `temp` and an attached database and verify the main-catalog boundary. Check an uncommitted main-schema change and its rollback.
- Observe the first module-registration call directly and exercise its failure path. Check availability on fresh handles and read-only and stored-SQL behavior alongside the existing shortcuts.
