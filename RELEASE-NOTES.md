SQLite Info Schema v0.15.0 migrates the companion `databases` view to a local `_databases` instance that reads native `PRAGMA database_list`. The view keeps its `seq, name, file` columns and `seq` ordering, follows attachment changes on the current connection, and works with either trusted-schema setting. The `is__databases` shortcut remains available.

`isa()` now creates a companion only when one is absent. Valid calls leave an existing companion in place. To change its alias or prefix, detach it explicitly before calling `isa()` again. Alias arguments that are SQLite keywords, including `'NULL'`, are rejected.

The release includes `infoschema.c` and `infoschema.c.sha256`.
