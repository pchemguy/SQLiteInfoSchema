# Retire the built-in reflection shortcuts

Remove the built-in `is__*` virtual tables and the code that exists to register or serve them. The information-schema companion views and their local `pragma_schema` helpers provide the corresponding metadata.

## Behavior

- Fresh connections no longer register any built-in `is__*` modules. Remove the shortcut definitions, backing queries, and obsolete consumers. Keep the shared virtual-table code used by the surviving helpers.
- The companion stats helper counts all registered modules, including modules supplied by applications whose names begin with `is__`. The companion modules view already lists the full registry.
- Apply the requested view prefix as supplied, including `is__` and case variants. Remove the special rewrite in `isa()`. Application-defined names remain subject to ordinary SQLite name resolution.
- Preserve the companion views, schema-aware helpers, and activation behavior under both `trusted_schema` settings.

## Upgrade and verification

Stored SQL that references a retired shortcut needs to migrate to a companion view or an available helper. Update active documentation, build and runtime probes, and tests to use the surviving interfaces. Include the old-to-new SQL mapping in upgrade documentation.

Verify fresh registration, all view and helper results, the full stats module count, literal view prefixes, and the absence of runtime dependencies on the shortcuts. Check both startup configurations and both trust settings. Published releases and closed campaign records serve as historical evidence.
