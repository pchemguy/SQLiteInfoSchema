SQLite Info Schema v0.3.0 adds four listings for the main database's stored catalog.

- `tables` and `views` return names and creation SQL. `indexes` includes the owning table and preserves SQL NULL for catalogued automatic indexes. `triggers` returns stored trigger definitions.
- New scans see uncommitted DDL and its rollback. Identically named objects in temporary and attached databases stay in their own catalogs.
- The custom GCC shell and Conda Python matched all ten shortcuts against their reference SQL, including a populated main database with two tables, one view, two indexes and one trigger. Native Windows execution remains unverified.

Download `infoschema.c` and its SHA-256 checksum, or use the tagged repository to build and run the shell and pytest suite.
