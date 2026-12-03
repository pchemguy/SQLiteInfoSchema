# Native backing for the databases view

Migrate the companion `databases` view from the `is__databases` shortcut to a local `_databases` virtual table created through the existing `pragma_schema` module. The local instance reads SQLite's native `PRAGMA database_list` on the calling connection.

## Behavior

- Keep the public `databases` view name, or `<prefix>databases` when a custom prefix is selected. Keep its `seq, name, file` columns and ascending `seq` order.
- Reflect the current connection, including its main database, the temp schema when present, and attachments including the companion. Fresh queries reflect attach and detach operations.
- Support reads with `trusted_schema` both on and off. Report the underlying SQLite error when the native inventory read is denied.
- Use the same module registration for the companion's local instance. Keep the existing `is__databases` shortcut and its consumers.

## Verification

Compare the companion view and its local backing table with native `PRAGMA database_list` after attaching and detaching databases on one of two connections. Cover the default and a custom companion name and prefix, the temp schema, both trust settings, and authorization failure and recovery.
