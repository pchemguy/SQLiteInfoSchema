# One virtual table module for the information schema

SQLite Info Schema exposes its current metadata through multiple eponymous virtual table registrations. Register a single read-only module, proposed as `pragma_schema`, to back the attached information schema. Each named virtual table instance uses that module and declares the columns for its selected metadata source. The module registry should have one InfoSchema entry even when activation installs multiple backing tables.

## Scope

- Keep the existing companion views as the application-facing metadata interface. Reflect the live catalog and connection inventories with the established projections, filters, ordering, and statistics.
- Create the backing virtual tables in the companion database before creating the dependent views. Let catalog projections share a catalog source and give inventories their own declarations. Use the same activation path for explicit `isa()` and automatic startup.
- Support both settings of `trusted_schema` through a read-only innocuous module. Limit dispatch to supported metadata operations. Read native metadata without registering table-valued PRAGMA modules as a side effect of InfoSchema's own queries.
- Retain the current attachment alias, view-prefix, activation opt-out, transaction, and failure-cleanup contracts. Backing tables are schema objects in the companion database.

## Direct shortcut compatibility

Retiring the direct `is__*` shortcuts is the proposed default for meeting the single-registration objective. Applications that query those names would move to the companion views. Existing stored views and triggers can reference the shortcuts without activating an attached schema. Their transition requires an explicit migration policy. Keeping all current eponymous shortcuts registered would preserve their module-list entries.

[Current activation and SQL contracts](SPEC.md)
