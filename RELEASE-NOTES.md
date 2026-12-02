SQLite Info Schema v0.9.2 renames the main catalog virtual table from `main_sqlite_schema` to `is__main_sqlite_schema`. Update direct queries and recreate stored views and triggers that reference the retired name. The companion view remains `main_schema` and exposes the same full catalog.

The companion `modules` view excludes names matching `is__*` with SQLite's case-sensitive `GLOB`. The direct `is__modules` virtual table and the `module_count` statistic still reflect the full registry.

The release includes `infoschema.c` and its SHA-256 checksum. The tagged source archive contains the matching tests and documentation.
