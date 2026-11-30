SQLite Info Schema v0.1.0 introduces `funcs`, a read-only virtual table that lists the functions registered on the current SQLite connection.

- Query `SELECT * FROM funcs;` immediately after opening the custom build. The six columns preserve the native function list, including multiple arities and tied registrations.
- The local MSVC preset and GCC hook stage `src/infoschema.c` and register the module through SQLite's per-connection dispatcher.
- The GCC build passed 14 pytest checks covering SQL behavior, cursor lifetime, allocation and backing-query failures. Native Windows execution remains unverified.

Download `infoschema.c` and `infoschema.c.sha256` for the extension source. The tagged repository includes the build hooks, Python test instructions and reference SQL.
