# Information schema inventory contract

With default activation, the attachment `information_schema` exposes `main_schema` and the six read-only views below. With a custom alias and prefix, qualify the view with that alias and concatenate the prefix to its base name. The prefix does not alter any virtual table name. Existing `isa()` arguments, reset, autoactivation controls, and return values apply.

| Base view name | Virtual table | Columns in order | Plain scan sort keys |
| --- | --- | --- | --- |
| `functions` | `is__functions` | `name, builtin, type, enc, narg, flags` | `builtin, name, narg` |
| `modules` | `is__modules` | `name` | `name` |
| `collations` | `is__collations` | `seq, name` | `seq` |
| `pragmas` | `is__pragmas` | `name` | `name` |
| `databases` | `is__databases` | `seq, name, file` | `seq` |
| `compile_options` | `is__compile_options` | `name, value` | `name` |

Sort keys are ascending. Ties may appear in either order. The views preserve values, storage classes and row multiplicities from the corresponding inventory. Options split at the first equals sign. Missing and empty suffixes both yield an empty text value. Subsequent equals signs remain in the value. The database view includes the companion itself and other databases visible to the connection.

All eleven prefixed virtual tables move from `is_` to `is__`. The four inventory names also expand to match their view base names. `main_sqlite_schema` keeps its unprefixed name. Applications update direct queries and stored SQL that refer to the old names. The renamed virtual tables preserve the v0.8.2 inventory query semantics, including connection-local metadata and native scan order for the direct `is__databases` shortcut. The six views use the innocuous virtual tables so both trusted-schema settings permit queries.

| v0.8.2 virtual table | Phase 9 virtual table |
| --- | --- |
| `is_funcs` | `is__functions` |
| `is_mods` | `is__modules` |
| `is_colls` | `is__collations` |
| `is_pragmas` | `is__pragmas` |
| `is_databases` | `is__databases` |
| `is_comps` | `is__compile_options` |
| `is_tables` | `is__tables` |
| `is_views` | `is__views` |
| `is_indexes` | `is__indexes` |
| `is_triggers` | `is__triggers` |
| `is_stats` | `is__stats` |

If a requested view prefix equals `is__` case-insensitively, remove its final underscore and preserve its letter case. Use the resulting prefix for all seven views and save it as the effective prefix before comparing configurations. For example, `isa('metadata', 'is__')` creates `metadata.is_functions` over `is__functions`, and a later request for `is_` is a no-op on that attachment. Other prefixes retain their supplied spelling.

A successful fresh activation installs the complete view set. Same-configuration activation retains the existing no-op semantics. After external detach, `isa()` recreates the set, including inside a caller savepoint on the custom amalgamation. The recreated views survive caller rollback and caller writes remain transactional. Reconfiguration and reset follow the existing rules, including attachment ownership, conflict handling and autocommit. If any view creation fails, return a SQLite error, follow the existing cleanup rules, and record no successful ownership of the failed attachment. Report cleanup failure if SQLite refuses to detach it.

## Acceptance

- Compare view columns, SQLite values, multiplicities and ordering to same-connection native reference queries under each trust setting. Compare function rows with order-insensitive tie handling. Check live changes in metadata and independent connections.
- Exercise default and custom alias and prefix, startup opt-outs, prefixes `is__`, `IS__`, `is_` and `is__audit_`, external detach and reactivation, caller rollback, reset and failed creation of a later view. Verify effective-prefix storage on a no-op and after reactivation. Check the original `main_schema` view and retained application attachments.
- Verify direct use under the new virtual table names and migration of a stored query that uses each old name. Run the existing suite against the rebuilt engine with fixture and example references updated.
