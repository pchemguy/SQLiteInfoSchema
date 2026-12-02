# Information schema inventory contract

With default activation, the attachment `information_schema` exposes `main_schema` and the six read-only views below. With a custom alias and prefix, qualify the view with that alias and concatenate the prefix to its base name. The prefix does not alter any virtual table name. Existing `isa()` arguments, reset, autoactivation controls, and return values apply.

| Base view name | Virtual table | Columns in order | Plain scan sort keys |
| --- | --- | --- | --- |
| `functions` | `is_functions` | `name, builtin, type, enc, narg, flags` | `builtin, name, narg` |
| `modules` | `is_modules` | `name` | `name` |
| `collations` | `is_collations` | `seq, name` | `seq` |
| `pragmas` | `is_pragmas` | `name` | `name` |
| `databases` | `is_databases` | `seq, name, file` | `seq` |
| `compile_options` | `is_compile_options` | `name, value` | `name` |

Sort keys are ascending. Ties may appear in either order. The views preserve values, storage classes and row multiplicities from the corresponding inventory. Options split at the first equals sign. Missing and empty suffixes both yield an empty text value. Subsequent equals signs remain in the value. The database view includes the companion itself and other databases visible to the connection.

Replace the four old registration names `is_funcs`, `is_mods`, `is_colls` and `is_comps`. Applications must update direct queries and stored SQL to use the new names. The new and retained virtual tables preserve the v0.8.2 inventory query semantics, including connection-local metadata and native scan order for the direct `is_databases` shortcut. The six views use the innocuous virtual tables so both trusted-schema settings permit queries. When the prefix matches `is_` case-insensitively, the generated view name equals its public virtual table name. The view selects through a distinct internal registration of the same virtual table definition so it remains queryable. Internal registration names may appear in the native module inventory.

A successful fresh activation installs the complete view set. Same-configuration activation retains the existing no-op semantics. After external detach, `isa()` recreates the set, including inside a caller savepoint on the custom amalgamation. The recreated views survive caller rollback and caller writes remain transactional. Reconfiguration and reset follow the existing rules, including attachment ownership, conflict handling and autocommit. If any view creation fails, return a SQLite error, follow the existing cleanup rules, and record no successful ownership of the failed attachment. Report cleanup failure if SQLite refuses to detach it.

## Acceptance

- Compare view columns, SQLite values, multiplicities and ordering to same-connection native reference queries under each trust setting. Compare function rows with order-insensitive tie handling. Check live changes in metadata and independent connections.
- Exercise default and custom alias and prefix, startup opt-outs, prefixes `is_` and `IS_`, external detach and reactivation, caller rollback, reset and failed creation of a later view. Check the original `main_schema` view and retained application attachments.
- Verify direct use under the new virtual table names and migration of a stored query that uses each old name. Run the existing suite against the rebuilt engine with fixture and example references updated.
