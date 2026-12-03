SQLite Info Schema v0.16.0 migrates the companion `tables`, `views`, `indexes`, and `triggers` views to local `pragma_schema` instances. The views preserve their main-schema results, including the existing projections, filters, and ordering.

The backing helpers `_tables`, `_views`, `_indexes`, and `_triggers` accept a schema name. For example, `SELECT * FROM information_schema._tables('aux');` lists tables in the attached `aux` database. An omitted argument, SQL NULL, or empty text selects `main`. Both trusted-schema settings work, and the existing `is__*` shortcuts remain available.

The release includes `infoschema.c` and `infoschema.c.sha256`.
