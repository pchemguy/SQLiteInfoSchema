# Companion relation column metadata specification

| Companion helper | Relation source | Leading visible column | Public view for `main` |
| --- | --- | --- | --- |
| `"~tables_columns"(schema)` | `"~tables"(schema)` | `table_name` | `tables_columns` |
| `"~views_columns"(schema)` | `"~views"(schema)` | `view_name` | `views_columns` |

Each row gives the owning relation name as TEXT, followed by `cid INTEGER, name TEXT, type TEXT, "notnull" INTEGER, dflt_value TEXT, pk INTEGER, hidden INTEGER`. These seven columns have the values and storage classes of `"~table_xinfo"(schema, relation_name)` for that relation. This includes any generated or hidden columns reported by SQLite. Relation membership and the live `hide_system` setting come from the catalog helper named above.

The single trailing hidden TEXT column `schema` supplies and reports the effective database selector. An omitted selector, SQL NULL, and empty or whitespace-only text select `main`. Other text selects the given database, including `temp` or an attachment. Existing schema validation and error rules apply. The helpers are read-only and empty listings return zero rows. The scan propagates authorization and native metadata errors. Callers can request a particular row order with an outer `ORDER BY`.

The public views use the full visible projection for `main`. Their names follow the companion's view prefix, while their helpers have fixed names. The active companion alias qualifies all four objects. Each object can be read with either `trusted_schema` setting.

## Acceptance

| Behavior | Evidence |
| --- | --- |
| Native columns | Compare both sets with a schema-qualified native `table_xinfo` call for every relation in the matching listing. Include similar table and view names, generated and hidden columns, and quoted names. |
| Schema and membership | Exercise `main`, `temp`, and an attachment with same-named relations, selector defaults and hidden input, and live `hide_system` changes. |
| Views and lifecycle | Compare the public views with their helpers for `main`; cover custom aliases and prefixes, both trust settings, denied metadata access and recovery, and activation cleanup. |
