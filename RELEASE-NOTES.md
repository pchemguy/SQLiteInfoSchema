# SQLite Info Schema 0.2.0

Adds eleven live inventories for statistics, tables and views and their columns, triggers, indexes, foreign keys and candidate source indexes. Each is available as an attached view and a direct `infoschema_*` helper. Custom schema names and suffixes apply throughout dependent queries.

Use SQLite 3.44 or later with JSON support. The [view reference](docs/dev/PROJECT.md) lists all 18 inventories and their columns.

## SQLite Info Schema 0.1.0

SQLite Info Schema 0.1.0 introduces seven live reflection views for collations, compile options, SQL functions, virtual table modules, PRAGMAs, attached databases and the main database catalog.

Load the extension and query `information_schema.functions`, or suppress automatic activation and call `isa(schema, suffix)` to choose public names. The same C source supports loadable and core builds. The views work with trusted_schema disabled.

Download `infoschema.c` and `infoschema.c.sha256` for the standalone source. The source archive includes build guidance, the project brief and pytest coverage.
