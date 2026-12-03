# Catalog and statistics companion views revision

V-001 keeps all four catalog virtual tables and removes the four predicate macros. The table and index queries exclude names matching `sqlite_*`. The mixed catalog still returns internal entries, including automatic indexes with SQL NULL.

V-002 adds the prefixed `tables`, `views`, `indexes`, `triggers`, and `stats` views. Each selects from its matching virtual table.

V-003 moves the ten count sources into the matching virtual tables. Functions still count distinct names. The module and index counts inherit their source filters. The count statements follow ordinary SQLite name resolution, including temporary objects that shadow a shortcut. The module inventory comparisons warm the scans before comparing, because SQLite registers table-valued PRAGMAs on first use.

V-004 updates the public guide, project documentation, exact SQL oracles, and affected tests. The default and compile-omitted GCC builds each passed 110 pytest cases from both pytest roots. The tests cover the names and columns of the companion views, both trust settings, explicit activation, live transaction changes, rollback, and the raw catalog entries. The [Windows x64 MSVC matrix](https://github.com/pchemguy/SQLiteInfoSchema/actions/runs/47037431850) built and tested the same candidate in both configurations. Each job passed 110 tests from both pytest roots. The README-free run passed 109 tests and skipped the README examples only, as did the Linux README-free check.
