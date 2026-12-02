# Phase 9 review

The phase includes six inventory views and eleven virtual table renames. The new views use the renamed sources under both schema trust settings. The migration guide documents all eleven names. The effective prefix rule applies to every view, including the original catalog. The attachment survives savepoint rollback with all initial views, and later caller changes follow SQLite's transaction rules.

| Verification | Result |
| --- | --- |
| Linux GCC with Conda Python | Default and compile-omitted builds each passed 107 cases from both pytest roots. Python mapped the exact candidate library and SQLite source `f39db0687e78bd8`. The no-README check passed 106 with one expected skip. |
| Windows x64 MSVC with Conda Python | Default and compile-omitted builds each passed 107 cases from both pytest roots. Both no-README checks passed 106 with one expected skip. Python mapped its replaced `Library/bin/sqlite3.dll` and reported SQLite source `e12381af0682749`. [Windows verification](https://github.com/pchemguy/SQLiteInfoSchema/actions/runs/46881291180) |
| SQLite debug assertions | All 24 targeted activation cases passed under GCC. |
| Release source | The candidate C source and test tree match the Windows-tested commit `37de2ba`. The released source SHA-256 is `49647a260fef96ade4e5c20ed0c50ee8308e98671fe506d07385b937481f19af`. The name gate accepted `infoschema.c` and `infoschema.c.sha256` and rejected a versioned test filename. |

Validation exercised SQL and native callbacks in the shell and Python. GUI behavior was outside this phase's verification.
