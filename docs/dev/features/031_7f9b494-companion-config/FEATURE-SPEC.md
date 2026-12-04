# Companion configuration specification

This feature changes the fixed table and index filter in the [main provider contract](../../SPEC.md#providers-and-result-behavior). The [feature brief](FEATURE.md) defines the scope and the [component design](FEATURE_DECOMPOSITION.md) owns the configuration schema and provider interactions.

## Configuration and activation

Successful activation creates the ordinary `"~config"` table in the private in-memory companion. Its name is fixed. The second argument to `isa()` prefixes public view names only, so `isa('metadata', 'app_')` creates `metadata.app_tables` alongside `metadata."~tables"` and `metadata."~config"`. All existing `isa()` arities, argument validation, startup policy, and repeated-activation behavior apply.

The `property` primary key uses `ON CONFLICT REPLACE`. A plain `INSERT` sets the value or replaces an existing row for that property. The strict `ANY` column preserves the storage class. `hide_system` accepts integer `0` and `1`. A plain insert with a NULL or any other value fails with a SQLite constraint error and preserves the previous value.

| Configuration | Companion table and index result |
| --- | --- |
| Missing property or integer `1` | Exclude catalog names matching `GLOB 'sqlite_*'`. |
| Integer `0` | Include all rows of the matching object type from the selected catalog. |

```sql
INSERT INTO information_schema."~config"(property, value)
VALUES ('hide_system', 0);
```

Reads see the setting visible to the caller's transaction on each new scan. Rollback restores the prior setting. Deleting the property restores the default. A valid repeated call to `isa()` preserves the property. A fresh activation after detachment starts with an empty config table. Configuration writes affect only that connection's companion.

## Scan and statistics scope

The local `"~tables"` and `"~indexes"` helpers read the property from the active companion alias and read catalog rows from the effective target schema. A same-named table in `main`, `temp`, or a different attached schema has no effect. The public views still target `main`. Their columns and plain scan order stay as defined by the main specification. The complete catalog, views and triggers listings, and independently named providers keep their existing contracts.

The companion `"~stats"` includes the table and index counts from the corresponding helpers for the same target schema. The public `stats` view targets `main`. Stats retain their keys, order, and value types. The existing `trusted_schema` and authorizer contracts apply to config-backed scans.

## Acceptance

| Area | Observable checks |
| --- | --- |
| SQL values | Insert integer `0` and then `1` with plain inserts. Verify a single row with integer storage class after each insert. Verify that NULL, nonbinary integers, real values and text values fail while preserving the previous value. |
| Catalogs and stats | Create an AUTOINCREMENT table and a UNIQUE autoindex in each of `main` and `aux`. Check the defaults, both modes, literal underscore matching, and stats/listing parity under both trust settings. Check the full catalog and independent providers. |
| Namespace | Use a custom companion alias and prefix. Put a conflicting setting in the target schema. Verify that public views target `main` and qualified helper calls use the selected target and the active companion's property. |
| Lifecycle | Verify rollback, property deletion, repeated activation, detach and recreate, and isolation between connections. Verify that activation failure at config-table creation follows existing cleanup and error handling. |
