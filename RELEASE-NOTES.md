v0.8.2 fixes `SELECT isa()` after the information schema has been detached in DB Browser’s normal read/write mode. DB Browser runs the query inside a savepoint. InfoSchema can now create its private in-memory companion at a free alias in that savepoint.

The new attachment and its initial view survive rollback. The caller retains control of unrelated writes and subsequent changes to the companion. Replacing or detaching an existing InfoSchema-owned attachment still requires autocommit.

Both build variants passed 101 tests from each pytest root on Linux GCC and native Windows MSVC. The release includes the tracked `infoschema.c` and its SHA-256 checksum. [Verification](https://github.com/pchemguy/SQLiteInfoSchema/actions/runs/46867090470)
