# Revision report: Manual activation under a client savepoint

Campaign `006_2e5ace8`, [plan](REVISION-PLAN.md), baseline `2e5ace8100a0c25215fdbcdd9b31945306c37c1e` (v0.8.1). [Tracking issue #88](https://github.com/pchemguy/SQLiteInfoSchema/issues/88)

## V-001 — Activate a missing companion inside an open transaction

DB Browser’s [read/write Execute SQL path](https://github.com/sqlitebrowser/sqlitebrowser/blob/v3.13.1/src/RunSql.cpp#L146-L175) adds a savepoint. Reproduced the five expected baseline failures on v0.8.1, including the direct query shape `SELECT isa() LIMIT 50 OFFSET 0` that models the results loader.

The amalgamated activator handles creation at a free alias in a caller transaction. It finishes only the private attachment’s initial B-tree transaction, so the attached database and its view survive rollback together. A subsequent change made by the application to that attachment still follows the caller’s savepoints. An existing owned attachment still requires autocommit for replacement or detach. A denied view creation cleans up the new attachment and propagates the original SQLite error.

The Linux default and compile-omitted GCC/Conda SQLite builds each passed **101 tests from both pytest roots**. The regressions verify release, commit, rollback to a savepoint and full rollback, later caller changes, and recovery after authorization denial. Native Windows verification follows using this candidate.
