# Database inventory contract

`CREATE VIRTUAL TABLE name USING pragma_schema(NULL, 'database_list')` declares `seq, name, file` without declared types. It accepts zero scan arguments. The existing inventory selection grammar applies and the creation schema argument has no effect. Each scan runs native `PRAGMA database_list` against the calling connection and propagates SQLite errors.

Activation creates the local read-only instance `_databases`. The companion `databases` view selects its three columns in ascending `seq` order and applies the configured prefix to the view name. Both sources can be read with either `trusted_schema` setting. Live queries reflect temp creation and attach and detach operations. Neither source adds a registration for the table-valued PRAGMA wrapper. The existing `is__databases` shortcut continues to work with its existing behavior.
