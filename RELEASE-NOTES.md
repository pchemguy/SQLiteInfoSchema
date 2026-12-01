**Breaking SQL change.** All eleven Info Schema virtual tables now use the `is_` prefix. v0.6.0 registers only the names in the right column.

| v0.5.0 | v0.6.0 |
| --- | --- |
| `databases` | `is_databases` |
| `tables` | `is_tables` |
| `views` | `is_views` |
| `indexes` | `is_indexes` |
| `triggers` | `is_triggers` |
| `funcs` | `is_funcs` |
| `colls` | `is_colls` |
| `mods` | `is_mods` |
| `pragmas` | `is_pragmas` |
| `comps` | `is_comps` |
| `stats` | `is_stats` |

Update direct queries, then drop and recreate affected application views and triggers in a transaction. Preserve references to ordinary application objects that happen to use an old name. For example, a query against an application table called `funcs` still reads that table. A query intended to list SQL functions must read `is_funcs`. Reopen the database, read migrated views and fire migrated triggers. A companion view in an attached `info_schema` can keep its own name. [Upgrade guide](https://github.com/pchemguy/SQLiteInfoSchema/blob/v0.6.0/README.md#upgrading-from-v050)

The native queries, column declarations and stored-schema behavior carry forward. The Linux GCC and native Windows x64 MSVC builds each passed 74 tests from both pytest roots. The build layout without a root README passed 73 tests on each platform and skipped only the README example. [Windows verification](https://github.com/pchemguy/SQLiteInfoSchema/actions/runs/46694881354/job/142812013341)

Download `infoschema.c` and `infoschema.c.sha256` for the extension source and its SHA-256 checksum. The tagged repository includes the custom SQLite build hooks, SQL reference and tests.
