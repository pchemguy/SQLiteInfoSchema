# Column metadata for a selected table

The active Info Schema companion exposes a read-only helper named `"~table_xinfo"`. Call it with the schema selector followed by the table name.

```sql
SELECT * FROM information_schema."~table_xinfo"('main', 'widget');
```

The helper returns the rows, values, and order of SQLite's native `PRAGMA schema.table_xinfo(table)` for that target. Its visible columns are `cid, name, type, notnull, dflt_value, pk, hidden`. It includes generated and hidden columns when SQLite reports them. The helper accepts views and virtual tables through the same PRAGMA.

The helper reads the requested table from `main`, `temp`, or an attached schema. The schema argument follows existing helper conventions for SQL NULL and blank text. The table argument is a name supplied as SQL text, so callers can use bound parameters and names containing spaces or quotes. A valid schema with a missing table returns the native empty result. An unavailable schema or invalid argument reports an error.

The helper lives in the active companion and works with a custom companion alias. It supports both `trusted_schema` settings and respects the caller's authorizer. Verification compares the helper with native PRAGMA output, including same-named objects in different schemas, quoted names, generated and hidden columns, and denied reads.
