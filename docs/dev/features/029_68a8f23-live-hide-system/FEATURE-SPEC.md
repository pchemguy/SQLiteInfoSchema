# Live system-object visibility and helper-backed stats specification

This feature refines [activation](../../SPEC.md#activation), [provider behavior](../../SPEC.md#providers-and-result-behavior), and [companion views](../../SPEC.md#companion-views). The [feature brief](FEATURE.md) owns scope and the [component design](FEATURE_DECOMPOSITION.md) owns state and query composition.

## Activation and visibility

Register four DIRECTONLY arities of the existing function, `isa()`, `isa(name)`, `isa(name, prefix)`, and `isa(name, prefix, hide_system)`. The first two inputs retain the existing TEXT, identifier, and alias validation rules. At creation the first argument names the information schema attachment and the second sets the public view prefix.

| Third argument | Companion table and index results |
| --- | --- |
| Omitted or integer `0` | Include SQLite system objects. Automatic activation uses this mode. |
| Integer `1` | Exclude names matching `GLOB 'sqlite_*'`. The underscore is literal. |
| Any other value | Report an SQL error and preserve the current mode and attachment. |

`hide_system` applies to the companion's `"~tables"` and `"~indexes"` helpers and their public views, including direct helper queries with a schema argument. It excludes SQLite-generated index names that match the same pattern. The full catalog, views, and triggers retain their existing membership. Independent named instances created with `pragma_schema` retain the behavior in the main specification, including when a companion is active on the same connection.

On an active owned companion, a valid call returns zero and updates only the visibility mode. The supplied name and prefix have no effect after validation. The new mode applies to subsequent scans on that connection, including re-execution of a prepared query. The attachment, alias, view prefix, caller transaction and savepoints remain in place. Failure during validation or ownership checks preserves the previous mode. Creating a fresh companion after detachment uses the supplied mode or its default. Existing activation failure and cleanup behavior continues to apply.

```sql
-- With the companion already active.
SELECT isa('', '', 1);
SELECT * FROM information_schema.tables;
SELECT isa('', '', 0);
```

## Schema and statistics contracts

Every schema-aware public companion view reads `main`. This includes `main_schema`, `tables`, `views`, `indexes`, `triggers`, and the schema-specific rows of `stats`. A custom alias or view prefix changes the object qualifiers and names only. Inventory views and connection-wide statistics describe the calling connection.

Direct companion helpers retain the existing schema input rules. Omission, SQL NULL, and blank text use `main`. An explicit text argument selects that schema. For example, `information_schema."~stats"('aux')` reports schema-specific values for `aux`, and `information_schema.stats` reports them for `main`.

In the companion stats result, calculate `tables`, `views`, `indexes`, and `triggers` with SQL `count(*)` over the matching companion helpers, all called with the same effective schema used for the header values and journal mode. Combine those rows with the other measurements via `UNION ALL`. Each catalog count equals the result of counting its helper under the same schema and visibility mode. Stats retain the sixteen keys, measurement order, storage classes, and schema input described in the main specification.

Independently created stats providers retain their existing self-contained query path. Companion views and helpers keep their read-only and trust-setting guarantees. The actual metadata reads are subject to the calling connection's authorizer. A missing effective schema or a failed helper read reports a SQLite error.

## Acceptance

| Contract | Observable evidence |
| --- | --- |
| Default and live visibility | On an automatically activated companion and on one created manually without the flag, compare system tables and automatic indexes with the native catalog. Toggle with `isa('', '', 1)` and `isa('', '', 0)` on the same attachment. Verify a known user object with a name beginning with `sqlite` and no literal underscore remains visible. |
| Input and attachment lifecycle | Verify all four arities, rejection of out-of-range integers and non-integer inputs, preservation of existing name and prefix validation, and unchanged attachment identity. An invalid update preserves visibility. Verify detach and recreate defaults, caller transaction preservation, and connection isolation. |
| Schema resolution and counts | Give `main` and `aux` distinct schema header values and catalog objects. Compare all six schema-aware public views with their `main` references under default and custom companion names. Check explicit helper reads of `aux`, including stats, under both filter modes and both trust settings. Compare all four counts with their helpers and verify stats key order and value types. |
| Compatibility and errors | Check standalone named providers with and without a companion, stored SQL reads under both trust settings, denial of a helper read, and recovery after clearing the authorizer. |
