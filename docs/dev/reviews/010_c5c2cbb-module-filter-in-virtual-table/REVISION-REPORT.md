# Module filter revision

V-001 moves the case-sensitive `WHERE name NOT GLOB 'is__*'` predicate from the companion view to the SQL backing `is__modules`. Direct queries and all companion configurations use the same filtered inventory. The statistic still counts the full registry through the native PRAGMA. The generated view uses the ordinary companion creation path.

The updated regression failed against v0.9.2 before the filter moved. The default and compile-omitted GCC builds with Conda Python each passed 108 pytest cases from both pytest roots. The tests compare the direct shortcut and default and prefixed companions with the same filtered native inventory. The [Windows x64 MSVC matrix](https://github.com/pchemguy/SQLiteInfoSchema/actions/runs/46954853646) built the same source with autoactivation enabled and compiled out. Both jobs passed 108 tests from each pytest root. Without the root README, each job passed 107 tests and skipped the README examples.
