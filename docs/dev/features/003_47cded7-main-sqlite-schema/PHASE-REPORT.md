# Phase 7 — Main schema catalog

**Passed.** Reviewed the [candidate](https://github.com/pchemguy/SQLiteInfoSchema/commit/c15957a4c69f2aafe0c866c2089b35a534824c24) from the [preparation merge](https://github.com/pchemguy/SQLiteInfoSchema/commit/e09ddffa310cdfe72eec105c575e85bc6a309744). The production change adds one three-line entry to the existing definition array. Removing it restores the released C source byte-for-byte. The existing declaration, constructor, cursor, planner and failure paths serve the new table.

| Environment | Repository root | `infoschema/` | Layout without root README |
| --- | --- | --- | --- |
| Linux GCC, Conda Python 3.14.10, pytest 9.2.0 | 81 passed | 81 passed | 80 passed, README example skipped |
| Windows x64 MSVC, Conda Python 3.14.10, pytest 9.2.0 | 81 passed | 81 passed | 80 passed, README example skipped |

The Linux GCC harness rebuilt SQLite from the candidate’s `src/infoschema.c` using the checkout hook and the `sqlite_build_conda.sh --preset bare` protocol. The prefix’s `conda/bin/python` mapped `conda/lib/libsqlite3.so.3.54.1` and the shell was `out/bin/sqlite3`. SQLite reported source ID `2026-12-01 12:28:04 11e29bab479771685ef816043c124ab1115711d1a8e9c529a7b48ee241912517`.

The Windows runner staged the same source, ran the MSVC preset from a Developer Command Prompt and installed the built DLL into its isolated Conda environment. Python at `D:\a\_temp\sqpy\python.exe` mapped `Library\bin\sqlite3.dll` in that prefix. The shell checks used `out\bin\sqlite3.exe`. SQLite reported source ID `2026-12-01 18:44:51 756cce3fd6a295c55048b42e17a680f0f636b7f386b4c2ae2ad8f0998cd360d7`. Both fixtures compared the mapped library to the actual build byte-for-byte. [Native Windows build and pytest log](https://github.com/pchemguy/SQLiteInfoSchema/actions/runs/46721974227/job/142909545744)

The [milestone report](7.1.md) records the first-registration and failure tests, native catalog rowids, schema scope, and stored SQL. The existing four type-specific catalog populations retain their own membership rules. The complete reference collection and README examples ran through the custom shell.

Release verification exercised the version-bearing filename rejection, all 38 naming vectors, the exact two-file inventory, and the checksum of an asset rebuilt from tracked source. The SHA-256 of `infoschema.c` is `b0634730a11dbdc7aaca2e94cb03ebbc23ef4171acea75bd5761014f167c9d7c`. [Release notes](../../../../RELEASE-NOTES.md) · [Implementation report](IMPLEMENTATION-REPORT.md)
