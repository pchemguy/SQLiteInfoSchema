SQLite Info Schema v0.4.0 completes the eleven-shortcut SQL surface with `stats`.

- `SELECT name, value FROM stats;` returns sixteen ordered measurements covering the SQLite build, main database settings, connection inventories and main catalog. Function counts use distinct names. Text and integer measurements keep their SQLite storage classes.
- All eleven modules are available on a fresh connection. Their catalog and statistics queries see the caller's transaction, including uncommitted changes and rollback.
- The same 50 pytest tests passed on the Info Schema-only and full ICU-enabled GCC builds with Conda Python. The tests include the documented shell and Python examples. The separately compiled source also loaded into ordinary SQLite 3.46.1.

Download `infoschema.c` and `infoschema.c.sha256` for the extension source. The tagged repository includes the build hooks, native reference queries and instructions for running pytest with the custom library. Native Windows/MSVC verification is tracked in [issue #38](https://github.com/pchemguy/SQLiteInfoSchema/issues/38).
