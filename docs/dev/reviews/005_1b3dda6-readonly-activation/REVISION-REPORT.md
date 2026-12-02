# Revision report: Native read-only activation

Campaign `005_1b3dda6`, [revision plan](REVISION-PLAN.md), baseline `1b3dda67af9e0046ef9047fcec2ad13abaaa49d2` (v0.8.0), on `revision/005_1b3dda6-readonly-activation` targeting `main`.

## V-001 — Fix direct read-only opens

The baseline native pytest probe failed with `SQLITE_READONLY` (8) on `sqlite3_open_v2(..., SQLITE_OPEN_READONLY, ...)`. The original Python test uses a read-only URI and does not exercise those same inherited flags. DB Browser for SQLite 3.13.1 uses the direct flags in its [initial read-only probe](https://github.com/sqlitebrowser/sqlitebrowser/blob/v3.13.1/src/sqlitedb.cpp#L399-L442).

The amalgamated build requests `mode=memory&cache=private` for the companion attachment. It temporarily enables URI parsing for that statement so a host that disabled URI handling still gets a memory database. It restores the open flags afterward. SQLite continues to enforce read-only access to `main`. Existing authorization, reset, and startup opt-outs continue to apply.

The native test now checks the exact read-only flags, view contents, no backing filename, denial of main-schema writes, and explicit activation after opting out. It disables host URI parsing to exercise the internal attachment path. The default and compile-omitted GCC/Conda builds each passed **96 tests from both pytest roots**. Native MSVC and the merged release are verified at campaign finalization.
