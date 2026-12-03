# Native inventory backing contract

| View | Local instance | Creation source | Visible columns | View sort keys |
| --- | --- | --- | --- | --- |
| `collations` | `_collations` | `collation_list` | `seq, name` | `seq` |
| `compile_options` | `_compile_options` | `compile_options` | `name, value` | `name` |
| `functions` | `_functions` | `function_list` | `name, builtin, type, enc, narg, flags` | `builtin, name, narg` |
| `pragmas` | `_pragmas` | `pragma_list` | `name` | `name` |

`CREATE VIRTUAL TABLE alias USING pragma_schema(NULL, 'source')` selects an inventory layout at creation and reconnection. These are connection-wide sources with no query arguments. Use the native PRAGMA statement for the selected source. Accept quoted or bare case-insensitive source names. Preserve existing source validation, catalog behavior, read-only and authorizer behavior. Each backing instance returns the listed columns without declared types. Native compile strings are split at the first equals sign. Bare options and empty suffixes return an empty text value.

Activation creates the four instances before their dependent views and uses their local names in the view definitions. The configured companion alias and view prefix apply. Active and compiled-out startup, caller transactions, ownership, failure cleanup and retry follow the existing contract. Both trust settings allow view reads.

Verify native row equality and the established sort order, including overload multiplicity. First scans do not register the table-valued PRAGMA wrappers. Check both trust settings, alias and prefix, per-connection live registrations, compile option suffixes and existing catalog and module inventory regressions.
