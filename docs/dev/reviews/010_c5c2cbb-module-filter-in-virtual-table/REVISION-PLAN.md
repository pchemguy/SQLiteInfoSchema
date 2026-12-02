# Move the module filter into the virtual table

Campaign `010_c5c2cbb` starts from `c5c2cbb3913b79d03be8e51aeba639acca5aa482` (v0.9.2) on `revision/010_c5c2cbb-module-filter-in-virtual-table` and targets `main`. [GitHub issue #103](https://github.com/pchemguy/SQLiteInfoSchema/issues/103)

V-001 moves `WHERE name NOT GLOB 'is__*'` from the generated companion `modules` view into the query backing `is__modules`. The shortcut reads the live `pragma_module_list`, filters names with the same case-sensitive SQLite predicate, and returns `name` in name order. The companion view reads the filtered shortcut without its own predicate. The `module_count` statistic still measures the full registry through the native PRAGMA.

Update the SQL reference, specification, README, and affected tests. Verify direct and companion results against the filtered native inventory, default and custom companion names, both trust settings, and the full module count. Run the custom builds before integration and release.
