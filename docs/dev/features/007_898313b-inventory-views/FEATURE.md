# Information schema inventory views

Add six read-only views to the in-memory information schema. Automatic activation and `isa()` create the views in the configured attachment with its saved view prefix. The default names are shown below.

| View | Backing virtual table | Columns | Default order |
| --- | --- | --- | --- |
| `functions` | `is__functions` | `name, builtin, type, enc, narg, flags` | `builtin, name, narg` |
| `modules` | `is__modules` | `name` | `name` |
| `collations` | `is__collations` | `seq, name` | `seq` |
| `pragmas` | `is__pragmas` | `name` | `name` |
| `databases` | `is__databases` | `seq, name, file` | `seq` |
| `compile_options` | `is__compile_options` | `name, value` | `name` |

Compile options split on the first equals sign. Options without an equals sign have an empty value. Rows reflect the current connection.

All eleven prefixed virtual tables move from `is_` to `is__`. The four inventory names also expand to match their view base names. `main_sqlite_schema` keeps its unprefixed name. Applications update direct queries and stored SQL that refer to the old names.

A requested `is__` view prefix is shortened to `is_`. Other prefixes keep their spelling.

Use the existing innocuous virtual table mechanism as the source for each inventory view so the views work with both SQLite trust settings. Keep `main_schema` and the existing activation, reset and savepoint behavior. A successful activation provides the complete view set under the configured names.
