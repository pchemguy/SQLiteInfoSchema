# SQLite Info Schema v0.19.0

- Show SQLite system tables and indexes by default. Call `SELECT isa('', '', 1);` on an active companion to hide `sqlite_*` entries, and `SELECT isa('', '', 0);` to show them again. The attachment, alias, and view prefix stay in place.
- Companion stats count the actual table, index, view, and trigger helpers. All public schema-aware views read `main`. Direct helper calls such as `information_schema."~stats"('aux')` still accept a schema argument.
- Companion helpers use a `~` prefix. Quote direct helper names in SQL, as in `information_schema."~tables"`.

The release includes `infoschema.c` and `infoschema.c.sha256`. All 198 tests passed at both pytest roots with Linux GCC builds that enable and compile out autoactivation.
