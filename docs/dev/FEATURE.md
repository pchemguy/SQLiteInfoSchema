# Module inventory through a named virtual table

Applications can query the connection's registered virtual-table modules through a view in the activated information schema, with `trusted_schema` either `ON` or `OFF`.

Activation creates a local `_modules` virtual table using the existing `pragma_schema` registration. In the proposed creation form, `USING pragma_schema(NULL, 'module_list')` selects a connection-wide inventory with one visible column, `name`. The table returns every name from native `PRAGMA module_list`, including all `is__*` names. Creating or querying it does not add a module registration.

The companion's `modules` view reads its local `_modules` instance and keeps the existing view prefix and alphabetical order. The view returns every module name, including `is__*` names. Existing catalog queries and named catalog instances keep their current columns and schema-selection behavior.

Acceptance compares the complete `_modules` result with native `PRAGMA module_list`, verifies that a registered `is__*` name appears in `_modules`, and confirms the registry has the same entries before and after the first scan. It compares the companion view with the complete native registry under both trust settings, checks the configured companion alias and view prefix, and verifies the existing catalog forms.
