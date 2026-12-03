# Native backing instances for companion inventory views

Applications can read the existing companion views for collations, compile options, SQL functions and supported PRAGMAs with `trusted_schema` either `ON` or `OFF`. Each view reads a named read-only instance in the same companion schema. All four instances reuse the existing `pragma_schema` registration, following the `_modules` pattern.

| Companion view | Local backing instance | Native source | Visible columns |
| --- | --- | --- | --- |
| `collations` | `_collations` | `PRAGMA collation_list` | `seq, name` |
| `compile_options` | `_compile_options` | `PRAGMA compile_options` | `name, value` |
| `functions` | `_functions` | `PRAGMA function_list` | `name, builtin, type, enc, narg, flags` |
| `pragmas` | `_pragmas` | `PRAGMA pragma_list` | `name` |

Activation creates the backing instances before the dependent views. Their layouts are selected at creation. Native statements supply the inventory without lazily registering the table-valued PRAGMA wrappers. The views retain their configured alias, prefix, column order, value types, row multiplicity and existing sort keys. Compile options retain the established first-equals split, including an empty value for bare flags and preservation of the rest of the suffix.

Verification compares the four views with the normalized native results under both trust settings. It checks registry membership across activation and first scans, live function and collation registrations on separate connections, compile-option values, and default and custom companion aliases and prefixes. This feature covers these four view migrations. Existing direct `is__*` interfaces remain available for their callers.
