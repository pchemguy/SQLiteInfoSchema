SQLite Info Schema v0.9.3 moves `WHERE name NOT GLOB 'is__*'` into the `is__modules` virtual table. Direct queries now omit names matching that case-sensitive pattern. The companion `modules` view reads the filtered virtual table and returns the same ordered inventory it did in v0.9.2.

The `module_count` statistic still counts the full registry. Use `pragma_module_list` to see the registered module names that the shortcut filters out.

The release includes `infoschema.c` and its SHA-256 checksum. The tagged source archive contains the matching tests and documentation.
