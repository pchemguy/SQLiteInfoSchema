# Information schema inventory views

Add six read-only views to the in-memory information schema. Automatic activation and `isa()` create the views in the configured attachment with its saved view prefix. The default names are shown below.

| View | Backing virtual table | Columns | Default order |
| --- | --- | --- | --- |
| `functions` | `is_functions` | `name, builtin, type, enc, narg, flags` | `builtin, name, narg` |
| `modules` | `is_modules` | `name` | `name` |
| `collations` | `is_collations` | `seq, name` | `seq` |
| `pragmas` | `is_pragmas` | `name` | `name` |
| `databases` | `is_databases` | `seq, name, file` | `seq` |
| `compile_options` | `is_compile_options` | `name, value` | `name` |

Compile options split on the first equals sign. Options without an equals sign have an empty value. Rows reflect the current connection.

The names `is_funcs`, `is_mods`, `is_colls` and `is_comps` become `is_functions`, `is_modules`, `is_collations` and `is_compile_options`. Applications need to update direct queries and stored SQL that use the old names. `is_pragmas` and `is_databases` already match their views.

Use the existing innocuous virtual table mechanism as the source for each inventory view so the views work with both SQLite trust settings. Keep `main_schema` and the existing activation, reset and savepoint behavior. A successful activation provides the complete view set under the configured names.
