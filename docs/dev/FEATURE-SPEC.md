# Module inventory instance contract

`CREATE VIRTUAL TABLE alias USING pragma_schema(NULL, 'module_list')` creates a read-only, one-column instance with `name TEXT`. A named instance selects its layout at creation and reconnection. The optional schema token follows the existing creation-argument grammar and has no effect on a module inventory, which reads the connection-wide registry. The source selector accepts the SQLite identifier or quoted name `module_list` case-insensitively. A malformed argument or unknown source is a SQLite error. Ordinary catalog creation and direct `pragma_schema` queries keep their existing interface. The inventory instance accepts zero query arguments.

The inventory executes native `PRAGMA module_list` on the calling connection and returns every row, including `is__*` names. Creating and scanning the instance neither registers another module nor causes registration of the table-valued PRAGMA wrapper. Each scan reflects the registry of the invoking connection. Backing errors propagate normally, including authorizer denial.

Activation creates `_modules` in the companion before creating views. The `modules` view reads local `_modules`, excludes names matching the case-sensitive pattern `is__*`, and orders results by name. Its configured prefix, alias and visibility under both values of `trusted_schema` apply. Existing activation ownership, bootstrap, transaction, rebuild and cleanup guarantees apply to both backing instances.

Acceptance checks native result equality and unchanged registry membership on first scan, module names introduced after activation, the one-column declaration, absence of extra registrations across connections, both trust settings, configured alias and prefix, cleanup after failure, and the existing catalog forms.
