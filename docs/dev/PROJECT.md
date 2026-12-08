# SQLite Info Schema

SQLite Info Schema gives SQL users and application developers seven live reflection views on each activated connection. A client can discover registered functions or inspect the main database catalog with ordinary SELECT statements. The extension also works with a read-only main database.

| View | Columns in order | Rows and ordering |
| --- | --- | --- |
| `collations` | name | Registered collations by name |
| `compile_options` | name, value | Compile options by name. Split at the first equals sign and use NULL when absent. |
| `functions` | name, builtin, type, enc, narg, flags | Function overloads by builtin, name, narg |
| `modules` | name | Registered modules by name, excluding names matching the case-sensitive SQLite GLOB pattern `pragma_*` |
| `pragmas` | name | Supported PRAGMAs by name |
| `databases` | seq, name, file | Attached databases by sequence number |
| `main_schema` | type, name, tbl_name, sql | Objects from `main.sqlite_schema` by type, tbl_name, name |

By default, clients can query `information_schema.collations` immediately. Builds and deployments can suppress automatic activation. In that case `SELECT isa('meta', '_info')` exposes the same inventory as `meta.collations_info`. All seven views use the same schema and suffix. While that schema remains attached, activation is idempotent. After detachment, a new activation may choose fresh names.

Developers maintain complete SQL statements in the embedded header of `src/infoschema.c`. Each public view reads its own innocuous eponymous helper. Verification compares the seven results with their reference queries on the same connection, including an application schema and locally registered objects. The remaining reflection queries are candidates for subsequent feature campaigns.

[Exploratory decisions](EXPLORATORY_NOTES.md) · [Reference SQL](../ai-logs/reflection/info_schema_fixed_sqlite.sql) · [Test schema](../ai-logs/test-schema/schema.sql)
