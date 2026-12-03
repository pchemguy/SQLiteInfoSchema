SQLite Info Schema v0.12.0 adds the read-only `pragma_schema` module for named catalog instances. `CREATE VIRTUAL TABLE temp.catalog_preview USING pragma_schema(main)` exposes the live main catalog. An omitted argument, bare `NULL`, or a blank string selects `main`.

Activation now creates `_catalog` in the companion database. The `main_schema` view reads that table under either `trusted_schema` setting and retains the original catalog rowids. The configured view prefix applies to `main_schema`. The module is always named `pragma_schema`, and the backing table is always named `_catalog`.

All existing `is__*` shortcuts remain available.

The release includes `infoschema.c` and its SHA-256 checksum.
