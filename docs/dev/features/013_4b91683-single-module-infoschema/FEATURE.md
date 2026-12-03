# Introduce the catalog backing module

This campaign is the first stage of moving SQLite Info Schema to one registered metadata module. It adds a read-only `pragma_schema` virtual table module for reading a database schema catalog and uses it to back the existing `main_schema` companion view.

## Catalog source

A named table instance supplies its optional source schema through the module arguments. For example, activation can create the backing table in the configured companion database with:

```sql
CREATE VIRTUAL TABLE information_schema._catalog USING pragma_schema;
```

`USING pragma_schema(aux)` selects the `aux` catalog. An omitted argument, the `NULL` token, or a blank string selects `main`. The argument belongs to the named backing table's definition. The companion view reads `_catalog` as a table in its own schema.

## Activation and compatibility

- Register `pragma_schema` in `infoschemaInit`. The common explicit and automatic activation path creates `_catalog` before the dependent `main_schema` view.
- Preserve the existing `main_schema` view name, prefix, columns, live main catalog rows, and sort order. The module is read-only and innocuous so the view works with either `trusted_schema` setting. Keep the existing activation and cleanup behavior.
- Keep the existing `is__*` shortcuts registered and the other views on their existing sources. Later stages migrate additional sources. Retire the shortcuts after the new design is fully implemented.
- This stage supports catalog reads only. PRAGMA dispatch and the single-entry end state are outside this campaign.

[Current activation and SQL contracts](../../SPEC.md)
