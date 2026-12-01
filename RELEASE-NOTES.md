SQLite Info Schema v0.5.0 lets stored views and triggers read all eleven reflection tables with `PRAGMA trusted_schema=OFF` or `ON`. The shared virtual-table constructor applies `SQLITE_VTAB_INNOCUOUS` and propagates any configuration error.

A companion view in an attached in-memory database can select a public shortcut, such as `comps` or `tables`, on the executing connection. The application owns the attachment and creates its views. The SQL projections, including splitting a compile option at its first equals sign, retain their existing behavior.

The GCC/Linux and x64 MSVC/Windows builds each passed all 72 tests from both pytest entry points. Tests read reopened views, fire persistent triggers and compare attached companion views with the same-connection results. [Windows verification](https://github.com/pchemguy/SQLiteInfoSchema/actions/runs/46683602199/job/142771373768)

Download `infoschema.c` and `infoschema.c.sha256` for the extension source and its checksum. The tagged repository includes the custom SQLite build hooks, tests and usage examples.
