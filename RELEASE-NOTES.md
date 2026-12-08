SQLite Info Schema 0.1.0 introduces seven live reflection views for collations, compile options, SQL functions, virtual table modules, PRAGMAs, attached databases and the main database catalog.

Load the extension and query `information_schema.functions`, or suppress automatic activation and call `isa(schema, suffix)` to choose public names. The same C source supports loadable and core builds. The views work with trusted_schema disabled.

Download `infoschema.c` and `infoschema.c.sha256` for the standalone source. The source archive includes build guidance, the project brief and pytest coverage.
