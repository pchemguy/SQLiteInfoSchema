# Table and view metadata in companion helpers

The companion helpers expose SQLite's table-list metadata together with the stored SQL for each table or view in the selected schema. A caller can inspect table classification, column counts, and table options in the same row as the definition.

| Helper | Visible columns, in order | Scan order |
| --- | --- | --- |
| `"~tables"` | `name, type, ncol, wr, strict, sql` | `type, name` |
| `"~views"` | `name, type, ncol, wr, strict, sql` | `name` |

Both helpers take their metadata from `pragma_table_list` and their SQL text from the selected schema's catalog. Match by name within that schema. The catalog entry kind selects table or view rows. The table-list `type` classifies table rows as ordinary, virtual, or shadow tables and is `'view'` for view rows. The shared column layout lets callers combine the results with `UNION ALL`. Use SQLite's column count, including generated and hidden columns, and its integer flags for `WITHOUT ROWID` and `STRICT`. The helpers continue to accept and expose the hidden `schema` selector.

Both helpers read `hide_system` from the owning companion's `"~config"`. Numeric zero includes names matching `sqlite_*`. Other values and a missing property exclude them. This applies to the selected catalog even when it is attached under another name. Companion stats count the rows from these helpers and reflect the same visibility setting.

The public `tables` and `views` views continue to expose `name, sql` for `main`. Independently created catalog instances retain their current projections. Code using `SELECT *` on a companion helper receives the expanded row shape. Direct helper queries and the views that consume them work with either `trusted_schema` setting.

Verification covers both helper projections and ordering, ordinary, virtual, and shadow tables, generated and hidden columns, strict and WITHOUT ROWID tables, duplicate names across schemas, and the visibility setting with default and custom companion aliases. It also checks agreement with the public views and companion stats.
