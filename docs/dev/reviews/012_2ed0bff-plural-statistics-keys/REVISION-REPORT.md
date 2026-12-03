# Plural statistics keys revision

V-001 renames the ten count keys in `is__stats` and its default and prefixed companion views. The implementation changes only the ten key strings in C. The sixteen-row order, result columns, types, and calculations stay the same. `functions_distinct` counts distinct function names.

V-002 updates the SQL specification, exact reference query, README examples, tests, and release notes. The tests verify the key sequence, count values, and retired keys. Queries through the default and custom companion views exercise both trust settings.

Both GCC builds and both [Windows x64 MSVC builds](https://github.com/pchemguy/SQLiteInfoSchema/actions/runs/47040693070) passed all 110 tests from both pytest roots with automatic activation enabled and compiled out. Runs without the root README passed 109 tests and skipped the README examples only.
