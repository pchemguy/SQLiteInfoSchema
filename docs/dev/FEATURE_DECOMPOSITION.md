# Companion relation metadata design

The existing activation, virtual-table module, schema selector, cursor and statistics architecture supports this feature.

- Associate both companion relation helpers with the owning attachment token. Select the expanded declarations only for verified companion instances. Keep the existing declarations for independently created providers.
- Build the companion scans from the owning attachment's `pragma_table_list()` and the selected database's `sqlite_schema`. Use the target schema identifier for the catalog and compare its text name case-insensitively in PRAGMA metadata. Return the supplied selector as the hidden `schema` value. Qualification keeps application tables in `main` or `temp` from supplying the metadata.
- Match the stored catalog kind and name. Return the PRAGMA classification and flags plus the catalog SQL. Read `hide_system` from the owning companion on each scan and reuse the existing statement and error lifecycle.
- The public views select their existing columns from the expanded helpers. Companion stats count existing helper rows for the same selected schema. Independent stats continue to use the standalone catalog scan.

Both expanded declarations expose TEXT `name`, `type` and `sql`, INTEGER `ncol`, `wr` and `strict`, and the trailing hidden TEXT `schema` selector.
