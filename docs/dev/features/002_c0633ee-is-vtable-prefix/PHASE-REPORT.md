# Phase 6 — Prefixed SQL names

**Passed.** Reviewed the full change from v0.5.0 through the [verified implementation](https://github.com/pchemguy/SQLiteInfoSchema/commit/ce569f9f2d0732a5238b32aee5379c3702a216d2). Removing `is_` from just the eleven registration strings restores the previous C source byte for byte. The same check against the SQL reference changes only its eleven headings. The module registry advertises the complete new set on two independent handles. The existing native SQL, constructor, authorization, read-only and cursor contracts passed.

| Environment | Root pytest | Nested pytest | Build layout without root README |
| --- | --- | --- | --- |
| Linux GCC, Conda Python 3.14.10, pytest 9.2.0 | 74 passed | 74 passed | 73 passed, README example skipped |
| Windows x64 MSVC, Conda Python 3.14.10, pytest 9.2.0 | 74 passed | 74 passed | 73 passed, README example skipped |

Each fixture compared the library mapped by Python with the actual custom build. The shell checks ran the native query oracle and README examples. GCC used SQLite source ID `2026-12-01 12:28:04 11e29bab479771685ef816043c124ab1115711d1a8e9c529a7b48ee241912517`. MSVC used `2026-12-01 16:36:08 607dffbefa7a80e421d93f20cb95a835fec41a21dc64faf622126332d829f50f`. [Native Windows build and test log](https://github.com/pchemguy/SQLiteInfoSchema/actions/runs/46694881354/job/142812013341)

The [milestone report](6.1.md) records the upgrade of a working v0.5.0 file and the self-contained pytest coverage. At both trust settings, reopened views and firing triggers switched to the new source, and an ordinary table retained its old name and data. A caller’s attached companion views continued to read the main catalog and current connection inventories through the prefixed modules.

Release verification passed the 38 filename-check vectors and the exact two-file source inventory. The SHA-256 of `infoschema.c` is `ca67ca0b12641bee4b445287777aedb0f72a3b28736abdaa5a41d51f457af1d5`. The [release notes](../../../../RELEASE-NOTES.md) contain all eleven migrations. The [implementation report](IMPLEMENTATION-REPORT.md) records the final disposition.
