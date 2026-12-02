# SQLite Info Schema handoff

The [module filter revision](reviews/010_c5c2cbb-module-filter-in-virtual-table/REVISION-REPORT.md) is verified for v0.9.3. The `is__modules` shortcut filters out names matching `is__*`, and the companion modules view reads that shortcut. The `module_count` statistic still counts the full registry.
