# Module inventory through a named virtual table

Applications can query the connection's registered virtual-table modules through a view in the activated information schema, with `trusted_schema` either `ON` or `OFF`.

Activation creates a local `_modules` virtual table using the existing `pragma_schema` registration. In the proposed creation form, `USING pragma_schema(NULL, 'module_list')` selects a connection-wide inventory with one visible column, `name`. The table reads native `PRAGMA module_list` internally. Creating or querying it does not add a module registration.

The companion's `modules` view reads its local `_modules` instance and keeps the existing view prefix and alphabetical order. The proposed view retains its current exclusion of `is__*` names. Direct reads of `_modules` expose the complete native inventory. Existing catalog queries and named catalog instances keep their current columns and schema-selection behavior.

Acceptance compares `_modules` with the native registry before and after the first scan, and queries the companion view under both trust settings. It also checks the configured companion alias and view prefix and verifies the existing catalog forms.
