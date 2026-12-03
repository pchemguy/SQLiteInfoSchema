SQLite Info Schema v0.17.0 migrates the companion `stats` view to the local `_stats` helper. The view keeps its sixteen measurements, column names, order, and value types.

Use `SELECT * FROM information_schema._stats('aux');` to read an attached database's headers, journal mode, and object counts. An omitted argument, SQL NULL, or empty text selects `main`. Inventory counts still describe the calling connection, and the existing `is__stats` shortcut remains available.

The helper reads native PRAGMAs without registering table-valued PRAGMA wrappers. The companion view works with either trusted-schema setting.

The release includes `infoschema.c` and `infoschema.c.sha256`.
