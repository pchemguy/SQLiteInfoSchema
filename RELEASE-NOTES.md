v0.7.0 adds `main_sqlite_schema`, a read-only virtual table registered first on every Info Schema connection. The name is unprefixed.

```sql
SELECT * FROM main_sqlite_schema;
```

The five visible columns are `rowid, type, name, tbl_name, sql`. Each row carries the original integer rowid from `main.sqlite_schema`, including after filtering or sorting. A plain scan excludes names matching `sqlite_*` and orders the result by `type, tbl_name, name`. The table reads the caller’s main database in its current transaction, including when referenced from a stored view, a firing trigger or a caller-created attached view.

The existing `is_*` tables keep their names and selection rules. For example, `is_indexes` still lists constraint-generated indexes with null SQL. [Catalog example](https://github.com/pchemguy/SQLiteInfoSchema/blob/v0.7.0/README.md#main-schema-catalog) · [Native reference SQL](https://github.com/pchemguy/SQLiteInfoSchema/blob/v0.7.0/docs/dev/spec/shortcuts.md#main_sqlite_schema)

The custom Linux GCC and Windows x64 MSVC builds each passed 81 tests from both pytest roots. Without the root README, both platforms passed 80 tests and skipped the README example. [Windows verification](https://github.com/pchemguy/SQLiteInfoSchema/actions/runs/46721974227/job/142909545744)

The release supplies the tracked source as `infoschema.c` and its SHA-256 checksum as `infoschema.c.sha256`.
