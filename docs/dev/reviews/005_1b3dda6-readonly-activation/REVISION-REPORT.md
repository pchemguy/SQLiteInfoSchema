# Revision report: Native read-only activation

Campaign `005_1b3dda6`, [revision plan](REVISION-PLAN.md), baseline `1b3dda67af9e0046ef9047fcec2ad13abaaa49d2` (v0.8.0), on `revision/005_1b3dda6-readonly-activation` targeting `main`.

## V-001 — Fix direct read-only opens

The baseline native pytest probe failed with `SQLITE_READONLY` (8) on `sqlite3_open_v2(..., SQLITE_OPEN_READONLY, ...)`. The original Python test uses a read-only URI and does not exercise those same inherited flags. DB Browser for SQLite 3.13.1 uses the direct flags in its [initial read-only probe](https://github.com/sqlitebrowser/sqlitebrowser/blob/v3.13.1/src/sqlitedb.cpp#L399-L442).

The amalgamated build requests `mode=memory&cache=private` for the companion attachment. It temporarily enables URI parsing for that statement so a host that disabled URI handling still gets a memory database. It restores the open flags afterward. SQLite continues to enforce read-only access to `main`. Existing authorization, reset, and startup opt-outs continue to apply.

The native test now checks the exact read-only flags, view contents, no backing filename, denial of main-schema writes, and explicit activation after opting out. It disables host URI parsing to exercise the internal attachment path. The default and compile-omitted GCC/Conda builds each passed **96 tests from both pytest roots**. The Windows results below use the same tracked extension source.

## Final verification and integration

Native Windows x64 MSVC verified candidate `c7fe8a9a1911ddf5540b549d8f00a1bf2490c8f2` with both the default and compile-omitted builds. Each passed **96 tests at both pytest roots**. The layout without the root README passed 95 with only the README example skipped on both Windows builds and the default Linux build. The native regression runs with default startup and the process opt-out followed by explicit activation. A separate Linux probe disabled SQLite’s attach-write policy, observed `SQLITE_READONLY` and successful cleanup, then enabled the policy and retried activation successfully. [Windows runs](https://github.com/pchemguy/SQLiteInfoSchema/actions/runs/46862194864)

The verification reproduces DB Browser’s C API probe with the rebuilt library. The DB Browser GUI itself and the reporter’s installation were outside the test environment.

The release asset gate passed all 38 naming vectors and the fixed two-file inventory after rejecting a version-bearing filename. Source SHA-256 `bf348c56594a4b1f4aa0456768351a89bbd5f1a56d6b91d46fe315a5869f82cd`. The integration commit records the complete revision tip and target; the v0.8.1 release uses the verified integrated source.
