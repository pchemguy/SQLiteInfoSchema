InfoSchema v0.9.0 adds six read-only views to the attached information schema. The views are `functions`, `modules`, `collations`, `pragmas`, `databases`, and `compile_options`. They reflect the current connection and can be queried with either setting of `trusted_schema`. Default startup and explicit `isa()` both create the complete view set, including `main_schema`. A requested view prefix of `is__`, in any letter case, loses its final underscore.

**SQL migration.** Update direct SQL and recreate stored views and triggers that reference the v0.8.2 names below. `main_sqlite_schema` keeps its name.

| v0.8.2 | v0.9.0 |
| --- | --- |
| `is_funcs` | `is__functions` |
| `is_mods` | `is__modules` |
| `is_colls` | `is__collations` |
| `is_comps` | `is__compile_options` |
| `is_pragmas` | `is__pragmas` |
| `is_databases` | `is__databases` |
| `is_tables` | `is__tables` |
| `is_views` | `is__views` |
| `is_indexes` | `is__indexes` |
| `is_triggers` | `is__triggers` |
| `is_stats` | `is__stats` |

The release includes `infoschema.c` for the custom SQLite build and its SHA-256 checksum. The source archive includes the matching tests and documentation.

The default and compile-omitted builds each passed 107 tests from both pytest roots on Linux GCC and native Windows x64 MSVC. [Windows verification](https://github.com/pchemguy/SQLiteInfoSchema/actions/runs/46881291180)
