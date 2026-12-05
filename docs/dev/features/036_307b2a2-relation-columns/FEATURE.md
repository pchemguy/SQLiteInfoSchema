# Columns of tables and views in a selected schema

The companion exposes two helpers, `"~tables_columns"(schema)` and `"~views_columns"(schema)`. They list the columns of every table or view returned by the matching catalog helper for the selected database.

```sql
SELECT * FROM information_schema."~tables_columns"('aux');
SELECT * FROM information_schema."~views_columns"('aux');
SELECT * FROM information_schema.tables_columns;
SELECT * FROM information_schema.views_columns;
```

The first result column identifies the owning relation as `table_name` or `view_name`. The next columns are `cid, name, type, notnull, dflt_value, pk, hidden` from the existing `"~table_xinfo"` helper for that relation in the selected schema. This includes generated and hidden columns reported by SQLite. Table membership comes from `"~tables"` and view membership comes from `"~views"`. Each helper reflects the companion's live `hide_system` setting through its catalog source.

The schema selector accepts `main`, `temp`, and attached databases. An omitted argument, SQL NULL, or blank text selects `main`. The public `tables_columns` and `views_columns` views use the same projections for `main`. A custom companion alias qualifies both helpers and views. The configured view prefix applies to the public views.

Callers can query the helpers and public views with either `trusted_schema` setting. Empty catalog listings produce zero rows. SQLite authorization failures and errors reading a listed relation propagate to the caller. Verification compares each result with the matching catalog helper joined to native column metadata, including same-named relations across schemas and live visibility changes.
