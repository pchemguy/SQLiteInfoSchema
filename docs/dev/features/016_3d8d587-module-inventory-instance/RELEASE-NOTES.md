SQLite Info Schema v0.13.0 adds a named `_modules` instance through the existing `pragma_schema` module. It reads native `PRAGMA module_list` and exposes one `name` column without adding a registration.

The companion `modules` view returns the full registry in name order, including `is__*` names, with `trusted_schema` either `ON` or `OFF`. The configured alias and view prefix apply. The direct catalog interface supports eponymous and named-instance queries, including an explicit schema argument.

The release includes `infoschema.c` and `infoschema.c.sha256`.
