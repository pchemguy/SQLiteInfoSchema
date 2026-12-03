# Local backing for the stats view

Migrate the companion `stats` view to a local `_stats` backing table using the existing `pragma_schema` module.

## SQL interface

Call the helper with a schema name, for example:

```sql
SELECT * FROM information_schema._stats('aux');
```

An omitted argument, SQL NULL, or empty text selects `main`, as with the typed catalog helpers. Accept bound parameters and use the existing catalog rules for quoted names, invalid arguments, and missing schemas. The companion `stats` view uses the helper's `main` default.

## Behavior

- Preserve the view name, configured prefix, `name, value` columns, and the sixteen existing measurements in their current order. Preserve each value's SQLite storage class.
- Read database headers, journal mode, and catalog counts from the selected schema. SQLite version, source ID, and inventory counts are connection-wide. The module measurement keeps its existing `is__*` exclusion and counts modules registered on that connection.
- Read measurements from the current connection and transaction. Use the migrated companion sources or equivalent native reads so the view's results are independent of the legacy shortcuts. The local backing works under both `trusted_schema` settings.
- Keep the existing `is__stats` shortcut and its behavior.

## Verification

Compare the companion view and its backing with the measurement contract on default and custom companion configurations. Cover omitted, NULL, empty, explicit and bound arguments, header and catalog differences between `main`, `temp`, and an attachment, connection-local inventories, registration counts, catalog changes and rollback, both trust settings, and read errors and recovery.
