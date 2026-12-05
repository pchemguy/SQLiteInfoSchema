# Companion relation metadata specification

The companion `"~tables"` and `"~views"` return `name, type, ncol, wr, strict, sql` in that order, with a trailing hidden TEXT `schema` selector. The declared types are TEXT, TEXT, INTEGER, INTEGER, INTEGER and TEXT. Existing selector defaults, overrides, error handling and connection isolation apply.

For the effective schema, join its catalog rows to `pragma_table_list()` by table or view name, restricting PRAGMA metadata to that schema. The type in the stored catalog determines membership. `"~tables"` accepts catalog tables and reports the PRAGMA type, including `table`, `virtual` and `shadow`. Its plain order is `type, name`. `"~views"` accepts catalog views and reports `'view'`. Its plain order is `name`. The PRAGMA supplies the column count, including hidden and generated columns, and the integer WITHOUT ROWID and STRICT flags. The catalog supplies the stored SQL.

Both helpers include names matching `sqlite_*` only when the owning companion's `hide_system` property `IS 0`. Each scan uses the setting visible to its SQL statement. The table-list classification does not participate in that name check. The query works in the public views with `trusted_schema` enabled or disabled. Application objects in `main` and `temp` named `pragma_table_list` do not supply the metadata.

Public `tables` and `views` return `name, sql` in name order from `main`. The companion stats table and view counts equal the corresponding filtered helper row counts for the target schema. Independent named providers retain their prior projections and catalog rules.

## Acceptance

| Behavior | Check |
| --- | --- |
| Metadata | Compare both helpers with native metadata and stored SQL. Include ordinary, virtual and shadow tables, generated and hidden columns, and STRICT and WITHOUT ROWID flags. Verify the shared projection supports a direct `UNION ALL`. |
| Schema and visibility | Compare same-named objects across attachments, case-insensitive and quoted schema selectors, and zero, nonzero and missing visibility properties. Scope settings to the owning alias. |
| Consumers | Verify public projections, order, stats parity, independent providers, and `trusted_schema` ON and OFF. Verify metadata and catalog authorization errors propagate and a subsequent authorized query succeeds. |
