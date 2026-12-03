SQLite Info Schema v0.11.0 renames ten keys in the `name` column of `is__stats` and its companion `stats` view. Update queries that filter on the old keys and application lookups keyed by those names. The sixteen-row order, columns, and calculations stay the same.

| Previous key | New key |
| --- | --- |
| `database_count` | `databases` |
| `function_count` | `functions_distinct` |
| `collation_count` | `collations` |
| `module_count` | `modules` |
| `pragma_count` | `pragmas` |
| `compile_option_count` | `compile_options` |
| `table_count` | `tables` |
| `view_count` | `views` |
| `index_count` | `indexes` |
| `trigger_count` | `triggers` |

`functions_distinct` still counts distinct function names.

The release includes `infoschema.c` and its SHA-256 checksum.
