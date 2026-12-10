# SQLite Info Schema

SQLite Info Schema gives SQL users and application developers 18 live reflection views on each activated connection and optional views for process variables and the configured autoextensions. A client can discover registered functions or inspect the main database catalog with ordinary SELECT statements. The extension also works with a read-only main database.

| View | Columns in order | Rows and ordering |
| --- | --- | --- |
| `collations` | name | Registered collations by name |
| `compile_options` | name, value | Compile options by name. Split at the first equals sign and use NULL when absent. |
| `functions` | name, builtin, type, enc, narg, flags | Function overloads by builtin, name, narg |
| `autoexts` (optional) | name | Distinct names of dispatched extensions and selected SQLite built-ins, ordered by name. |
| `modules` | name | Registered modules by name, excluding names matching the case-sensitive SQLite GLOB pattern `pragma_*` |
| `pragmas` | name | Supported PRAGMAs by name |
| `databases` | seq, name, file | Attached databases by sequence number |
| `main_schema` | type, name, tbl_name, sql | Objects from `main.sqlite_schema` by type, tbl_name, name |
| `stats` | name, value | Version, optional `sqlite_path`, source ID, PRAGMA values, registration and attachment counts, then counts by object type present in main. Values retain their SQLite storage class. |
| `tables` | tbl_name, type, ncol, wr, strict, sql | Main tables, including virtual and shadow tables, by type and table name. |
| `tables_nosqlite` | Same as `tables` | Same order, excludes table names matching `sqlite_*`. |
| `tables_columns` | tbl_name, cid, name, type, notnull, dflt_value, pk, hidden | One row per column. Hidden labels are normal, hidden, dynamic (virtual generated), or stored. Row order is unspecified. |
| `views` | tbl_name, type, ncol, wr, strict, sql | Main views by type and table name. The wr and strict columns are NULL. |
| `views_columns` | Same as `tables_columns` | Main view columns. The notnull, pk and hidden columns are NULL. Row order is unspecified. |
| `triggers` | name, tbl_name, sql | Main triggers by owning table or view name, then trigger name. |
| `indexes` | tbl_name, name, unique, origin, partial, columns, desc, coll, sql | Main indexes by table and index name. Key columns, sort directions and collations are JSON arrays in key order. Expression column names and automatic index SQL are NULL. |
| `indexes_nosqlite` | Same as `indexes` | Same order, excludes index names matching `sqlite_*`. |
| `fkeys` | src_table, src_cols, dst_table, dst_cols, on_update, on_delete, fk_id | One row per foreign key, ordered by source and destination table. JSON arrays preserve column order. |
| `fkey_src_indexes` | src_table, src_cols, candidate_index, index_columns | Indexes whose leading columns match the foreign key source columns. Unmatched keys have NULL index fields. Ordered by source table, candidate index and source columns. |
| `environ` (optional) | name, value | Process environment at scan start. Scalar text or a JSON list, with no row ordering guarantee. |

Enable the additional inventory and [SQLite binary path](SPEC.md#sqlite-binary-path) with a nonzero `SQLITE_ENABLE_ENVIRON` definition only where stored SQL may read process secrets. [Environment contract](SPEC.md#process-environment)

By default, clients can query `information_schema.collations` immediately. Builds and deployments can suppress automatic activation. In that case `SELECT isa('meta', '_info')` exposes the same inventory as `meta.collations_info`. All views use the same schema and suffix. While that schema remains attached, activation is idempotent. After detachment, a new activation may choose fresh names.

Developers maintain complete SQL statements in the embedded header of `src/infoschema.c`. Live views read innocuous eponymous helpers. [`autoexts`](SPEC.md#autoextension-registry) reads the build's constant list directly. Verification checks the native inventory against synthetic variables and compares the 18 SQL-backed helpers and views with their reference queries on the same connection, including an application schema and locally registered objects.

[Exploratory decisions](EXPLORATORY_NOTES.md) · [Reference SQL](../ai-logs/reflection/info_schema_fixed_sqlite.sql) · [Test schema](../ai-logs/test-schema/schema.sql)
