v0.8.1 fixes InfoSchema activation when a client opens a database with `SQLITE_OPEN_READONLY`. DB Browser for SQLite uses this mode for its initial schema probe and could report “Invalid file format” for a valid database with v0.8.0.

The companion schema remains private and in memory. It is writable for view creation while `main` stays read-only. This works for default startup and explicit `isa()`, including in builds that omit automatic activation.

Linux GCC and native Windows MSVC each passed 96 tests from both pytest roots, with and without automatic activation compiled in. The release includes the tracked `infoschema.c` and its SHA-256 checksum. [Verification](https://github.com/pchemguy/SQLiteInfoSchema/actions/runs/46862194864)
