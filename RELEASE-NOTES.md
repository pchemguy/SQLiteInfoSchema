# SQLite Info Schema 0.6.0

SQLite Info Schema 0.6.0 adds [`information_schema.autoexts`](https://github.com/pchemguy/SQLiteInfoSchema/blob/v0.6.0/README.md#autoexts-optional). Query it to see which extensions the build selected through its dispatcher and which of eight supported SQLite built-ins it includes.

```sql
SELECT name FROM information_schema.autoexts;
```

The view returns distinct names in alphabetical order. It describes the build and does not track extensions loaded later or the success of initialization calls. It works independently of `SQLITE_ENABLE_ENVIRON`.

**Building and upgrading.** The standard loadable build omits this view. For a bundled build, use the [matching generator and source](https://github.com/pchemguy/SQLiteInfoSchema/blob/v0.6.0/README.md#bundled-sqlite-core). Refresh cached copies of `infoschema.c`, regenerate `misc_ext_init.c` and place it before `infoschema.c` in the amalgamation. The generator now supplies comma-terminated entries and Info Schema adds the built-ins and array brackets.

**Testing.** The pytest suite now supports builds with automatic activation compiled out and checks the SQLite binary path against the active Python installation. [Verification](https://github.com/pchemguy/SQLiteInfoSchema/blob/v0.6.0/docs/dev/reviews/017_0b8d1fe-readme/REVISION-REPORT.md) covered eight Linux build configurations.

Download `infoschema.c` and `infoschema.c.sha256` for the single-file distribution. The [source archive](https://github.com/pchemguy/SQLiteInfoSchema/archive/refs/tags/v0.6.0.zip) includes the generator, build scripts and tests.

# SQLite Info Schema 0.5.0

Use `SELECT infoschema_sqlite_path();` to identify the SQLite library or executable serving the current connection. The same value appears as the second measurement in `infoschema_stats` and `information_schema.stats`, under `sqlite_path`. The function works before manual activation and after `DETACH`.

The result preserves the loader's spelling, including relative paths. If the path is unavailable, the function and measurement return SQL NULL. Windows uses the wide-character module APIs. Linux, macOS and supported BSD systems use `dladdr`. Some Linux toolchains require `-ldl`.

A nonzero `SQLITE_ENABLE_ENVIRON` enables both binary path reporting and environment inspection. An undefined or zero switch omits both. The included MSVC extras wrapper now enables this option. Use it only where stored SQL may access process secrets and the engine path, even with `trusted_schema=OFF`.

The [verification report](https://github.com/pchemguy/SQLiteInfoSchema/blob/v0.5.0/docs/dev/features/011_a05e84f-sqlite-path/PHASE-REPORT.md) covers Linux loadable and bundled builds, DB Browser, Letos and cross-compilation limits.

# SQLite Info Schema 0.4.0

SQLite Info Schema adds the optional `infoschema_environ` virtual table and `information_schema.environ(name, value)` view. Each scan reads a fresh process environment snapshot. Values containing a semicolon on Windows or a colon elsewhere become JSON arrays. Empty and space-only elements drop out. Other values remain text.

Set `SQLITE_ENABLE_ENVIRON=1` when compiling the loadable extension or bundled core to enable it. Any nonzero integer works. Leaving the macro undefined or setting it to zero keeps the original 18 views.

**Access warning.** The helper uses `SQLITE_VTAB_INNOCUOUS`. Stored SQL can read process secrets even with `trusted_schema=OFF`. Enable this feature only for trusted workloads.

[Usage and examples](https://github.com/pchemguy/SQLiteInfoSchema/blob/v0.4.0/README.md#environ-optional) · [Verification](https://github.com/pchemguy/SQLiteInfoSchema/blob/v0.4.0/docs/dev/features/009_3f2b71b-environ/PHASE-REPORT.md)

Download `infoschema.c` and `infoschema.c.sha256` for the single-file distribution.

## SQLite Info Schema 0.3.1

This source-documentation patch explains how an InfoSchema view reaches its inventory query, who owns each cursor's prepared statement, and how activation handles repeated calls, partial failures and caller savepoints. [Reviewed changes](https://github.com/pchemguy/SQLiteInfoSchema/pull/25)

The SQL interface and runtime behavior are unchanged from 0.3.0. Preprocessed C matched in four build configurations. All 113 pytest cases passed on Linux with both the loadable extension and the bundled SQLite core.

Download `infoschema.c` and `infoschema.c.sha256` for the single-file distribution.

## SQLite Info Schema 0.3.0

SQLite Info Schema now reads column, index and foreign-key metadata from `main` even when a TEMP table, view or index has the same name. The fix applies to the public views and their direct helpers, including the candidate source indexes reported by `fkey_src_indexes`. [Issue #24](https://github.com/pchemguy/SQLiteInfoSchema/issues/24)

The README now describes all 18 inventories, with a separate reference for engine and connection metadata and for objects in `main`. It includes a worked foreign-key index example, activation and DB Browser guidance, build instructions and a maintainer's guide to the C source. [README](https://github.com/pchemguy/SQLiteInfoSchema/blob/v0.3.0/README.md)

All 113 pytest cases passed on Linux with the loadable extension (SQLite 3.46.1) and the bundled core (SQLite 3.50.4), including the 16 TEMP-shadowing regressions.

## SQLite Info Schema 0.2.0

Adds eleven live inventories for statistics, tables and views and their columns, triggers, indexes, foreign keys and candidate source indexes. Each is available as an attached view and a direct `infoschema_*` helper. Custom schema names and suffixes apply throughout dependent queries.

Use SQLite 3.44 or later with JSON support. The [view reference](docs/dev/PROJECT.md) lists all 18 inventories and their columns.

## SQLite Info Schema 0.1.0

SQLite Info Schema 0.1.0 introduces seven live reflection views for collations, compile options, SQL functions, virtual table modules, PRAGMAs, attached databases and the main database catalog.

Load the extension and query `information_schema.functions`, or suppress automatic activation and call `isa(schema, suffix)` to choose public names. The same C source supports loadable and core builds. The views work with trusted_schema disabled.

Download `infoschema.c` and `infoschema.c.sha256` for the standalone source. The source archive includes build guidance, the project brief and pytest coverage.
