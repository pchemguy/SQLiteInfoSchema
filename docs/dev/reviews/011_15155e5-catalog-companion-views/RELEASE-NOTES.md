SQLite Info Schema v0.10.0 adds the companion views `tables`, `views`, `indexes`, `triggers`, and `stats`. Each uses the configured view prefix and reads its matching `is__*` virtual table.

The table and index listings exclude names matching `sqlite_*`. The mixed catalog still includes internal tables and automatic indexes.

The ten statistics counts now read the corresponding virtual tables. The module and index counts inherit their filters, and the function count still counts distinct names. SQLite's ordinary name resolution applies to the count sources.

The release includes `infoschema.c` and its SHA-256 checksum. The tagged source archive contains the matching tests and documentation.
