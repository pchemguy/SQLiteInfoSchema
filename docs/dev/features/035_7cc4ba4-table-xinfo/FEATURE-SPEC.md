# Companion table column metadata specification

```sql
SELECT * FROM information_schema."~table_xinfo"('main', 'widget');
```

`"~table_xinfo"(schema, table)` is a read-only named instance available in every activated companion. Use the active companion alias to qualify the helper. The visible metadata is equivalent to `PRAGMA schema.table_xinfo(table)` on that connection, with the native column names, values, storage classes, and scan order.

| Position | Column | Declared type |
| --- | --- | --- |
| 1 | `cid` | INTEGER |
| 2 | `name` | TEXT |
| 3 | `type` | TEXT |
| 4 | `notnull` | INTEGER |
| 5 | `dflt_value` | TEXT |
| 6 | `pk` | INTEGER |
| 7 | `hidden` | INTEGER |

The trailing hidden TEXT columns are `schema` and `table`, in argument order. SQL NULL and empty or whitespace-only schema text select `main`. An explicit nonblank schema selects that database, including `temp` and other attachments. The table name must be SQL text. Both inputs admit bound values and names with spaces and quotes. A missing table argument, a nontext table value, a nontext schema value other than NULL, and embedded NUL in either input produce an error. Unknown databases produce an error. A missing table in an existing database returns zero rows, including when an empty name has no corresponding table.

The native result includes SQLite's metadata for views, virtual tables, generated columns and hidden columns. The companion's `hide_system` property does not affect this result. Direct queries and stored views can read the helper in both `trusted_schema` modes. The caller's authorizer can deny the native PRAGMA. Existing public views retain their current projections.

## Acceptance

| Behavior | Check |
| --- | --- |
| Native metadata | Compare each result and ordered column name with the schema-qualified PRAGMA, including generated and virtual-table hidden columns and views. |
| Target selection | Distinguish duplicate names in `main`, `temp`, and an attachment. Cover NULL, blank text, bound values, correlated values, and quoted names. |
| Lifecycle and authority | Verify the default and custom aliases, trust settings, missing or invalid targets, authorization failure, and subsequent recovery. |
