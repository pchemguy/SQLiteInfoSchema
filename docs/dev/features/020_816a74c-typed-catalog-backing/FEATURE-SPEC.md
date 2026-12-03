# Schema-aware typed catalog contract

Select a typed catalog instance with `CREATE VIRTUAL TABLE name USING pragma_schema(NULL, 'tables')`, or use `views`, `indexes`, or `triggers` as the selector. The companion names are `_tables`, `_views`, `_indexes`, and `_triggers`. Each companion helper defaults to main for omitted input, SQL NULL, and empty or whitespace-only text. Other text selects that schema on the same connection. Use the existing catalog rules for named creation defaults, query overrides, bound inputs, invalid values, missing schemas, and authorization errors.

| Helper | Visible columns | Ordered by | Filter |
| --- | --- | --- | --- |
| _tables | name, sql | name | Tables excluding names matching `sqlite_*` |
| _views | name, sql | name | Views |
| _indexes | name, tbl_name, sql | tbl_name, name | Indexes excluding names matching `sqlite_*` |
| _triggers | name, sql | name | Triggers |

Visible columns retain their text declarations and native SQLite values. The `schema_name` input is hidden from star expansion. Each SQL view reads its companion helper and retains its name, prefix behavior, columns, filter, and sort keys. Both trust settings permit reads. The full catalog and legacy shortcuts retain their supported SQL.
