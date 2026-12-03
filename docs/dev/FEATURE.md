# Local backing for the stats view

Migrate the companion `stats` view to a local `_stats` backing table using the existing `pragma_schema` module.

## Behavior

- Preserve the view name, configured prefix, `name, value` columns, and the sixteen existing measurements in their current order. Preserve each value's SQLite storage class.
- Keep database headers, journal mode, and catalog counts scoped to `main`. Inventory counts still reflect the calling connection. The module measurement keeps its existing `is__*` exclusion and counts modules registered on that connection.
- Read measurements from the current connection and transaction. Use the migrated companion sources or equivalent native reads so the view's results are independent of the legacy shortcuts. The local backing works under both `trusted_schema` settings.
- Keep the existing `is__stats` shortcut and its behavior.

## Verification

Compare the companion view and its backing with the measurement contract on default and custom companion configurations. Cover header differences between main and an attached database, connection-local inventories, registration counts, catalog changes and rollback, both trust settings, and read errors and recovery.
