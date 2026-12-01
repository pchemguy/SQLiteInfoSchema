# Prefix the Info Schema virtual-table names

Register each Info Schema reflection table under its existing SQL name with `is_` prepended. Applications can then recognize the extension’s tables in queries and distinguish names such as `is_tables` from their own schema objects.

| Released name in v0.5.0 | Proposed SQL name |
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

## SQL migration

The proposed release registers only the prefixed names. Client queries, shell scripts and stored view or trigger definitions that refer to these modules must use the new names. An existing database may still contain an application table or view named `tables` or `funcs`. Update references according to which object the caller intended. SQLite’s normal name resolution also applies if an application already has an object named `is_tables`. The application owns the migration of its stored SQL.

For example, after the application attaches an in-memory database as `info_schema`, its companion view can keep its own name and read from the renamed virtual table.

```sql
CREATE VIEW info_schema.build_options AS
SELECT name, value FROM is_comps;
```

## Reflection behavior

The rename applies to the SQL module registrations. The [reflection queries](../../spec/shortcuts.md) continue to define columns, values, types, ordering and database scope. The native SQLite names in those queries, including `pragma_compile_options`, retain their meanings. `is_mods` reflects the new names in the live module registry. Keys such as `table_count` in `is_stats` keep their documented spelling.

On a fresh connection, `pragma_module_list` must include every proposed name. Each virtual table must support the current read-only, eponymous-only interface and existing `trusted_schema` behavior in direct SQL, persistent views, firing triggers and caller-created companion views. The build flag `SQLITE_ENABLE_INFOSCHEMA` and dispatcher entry point `sqlite3InfoschemaInit` continue to identify the extension. The [specification](../../SPEC.md) and [stored-schema verification](../001_335f2a9-innocuous-vtables/PHASE-REPORT.md) describe the released behavior to exercise under the new names.

The proposed version is v0.6.0, the next minor in the project’s 0.x series. Its release notes should identify the SQL rename as breaking and include the mapping above. Implementation includes updating the project’s queries, probes, tests and usage examples that consume the public names.
