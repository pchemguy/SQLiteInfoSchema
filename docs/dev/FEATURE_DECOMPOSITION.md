# Component design for stored-schema access

## Configuration and cleanup

The module descriptor binds all eleven definitions to `infoschemaConnect`. The constructor initializes `*out` to null, allocates its wrapper, declares the table, and calls `sqlite3_vtab_config(db, SQLITE_VTAB_INNOCUOUS)`. It assigns `*out` only after both SQLite operations succeed. The declaration and configuration share the existing cleanup path. A failure propagates its original code. `xCreate`, `xDestroy` and `xUpdate` stay null. The existing native callback harness can check the option, call count, error code, ownership and successful retry.

## SQL ownership

`comps` splits each option at the first equals sign with SQLite's `instr` and `substr` expressions. The maintainer selected SQL so the same projection can be used in the planned `info_schema` views. The regression with `OPT=a=b` exercises the production projection. A separate test compares the shortcut with the actual build's `PRAGMA compile_options`. [Inventory tests](../../infoschema/tests/test_inventories.py) · [SQL reference](spec/shortcuts.md)

The feature gives stored views and triggers access to the existing eponymous tables. Verification includes an explicitly attached schema named `info_schema` with an ordinary view that reads a shortcut by its public name. The application creates the view for this test. Creation of the planned view collection is a separate feature.

## Trust review

The constructor controls whether stored SQL may use an Info Schema table. Its backing SELECT is prepared separately. Table-name lookup and application overrides of functions such as `substr` are distinct from the SQL projection itself. The [architecture assessment](FEATURE_ARCHITECTURE.md) records the affected sources. The remaining product question is which database schemas and application registrations may supply these names. An application-controlled contract can preserve the current backing statements. Supporting arbitrary third-party databases requires a design that also enforces that trust boundary during the inner reads. Both cases retain SQL parsing.

A persistent view and a firing trigger must each be tested after reopening the database, with both trust settings set explicitly. Results are compared on the handle that executes the stored SQL. The existing [native fault tests](../../infoschema/tests/native/faults.c) cover constructor and cursor ownership.
