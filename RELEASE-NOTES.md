# SQLite Info Schema v0.22.0

- Query `information_schema."~table_xinfo"(schema, table)` for SQLite's native column metadata, including generated and hidden columns, with either `trusted_schema` setting. SQL NULL and blank schema text select `main`.
- The public `tables` and `views` views return `name, type, ncol, wr, strict, sql` in name order. Queries that require the earlier two-column projection can select `name, sql` explicitly.
- The companion's `hide_system` property accepts text `'0'` and `'1'` as well as the corresponding integers.

## Package and verification

The release includes `infoschema.c` and `infoschema.c.sha256`. All 212 tests passed from both pytest roots using Linux GCC builds with startup activation enabled and compiled out. Native Windows verification was unavailable.
