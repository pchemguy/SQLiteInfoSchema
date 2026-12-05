# SQLite Info Schema v0.21.0

- The companion `"~tables"` and `"~views"` now return `name, type, ncol, wr, strict, sql`. The table helper distinguishes ordinary, virtual, and shadow tables and sorts by type and name. The view helper reports `'view'` and sorts by name. Both accept the existing schema selector. Public `tables` and `views` continue to expose `name, sql` for `main`.
- The companion table, view, and index helpers read `hide_system` from their owning attachment. Activation initializes it to integer `1`. Numeric zero includes names matching `sqlite_*`. Other values and a missing property use the default exclusion. Companion stats count the same helper rows.
- The public `modules` view and stats module count exclude names matching `pragma_*`. The `"~modules"` helper exposes the full registry. Journal mode and connection inventories are measured through SQLite's table-valued PRAGMAs.

## Upgrade

Use `infoschema_helper` in place of `pragma_schema` and `schema` in place of the hidden column `schema_name`. For persistent virtual tables registered with the former module name, use the [migration procedure](https://github.com/pchemguy/SQLiteInfoSchema/blob/v0.21.0/README.md#upgrade-to-infoschema_helper). Queries using `SELECT *` on either expanded companion helper now receive six visible columns.

## Package and verification

The release includes `infoschema.c` and `infoschema.c.sha256`. All 206 tests passed at both pytest roots with Linux GCC builds with startup activation enabled and compiled out. Windows native verification was unavailable.
