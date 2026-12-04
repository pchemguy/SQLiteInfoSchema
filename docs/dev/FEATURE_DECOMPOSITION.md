# Design for live visibility and stats schema selection

The [feature brief](FEATURE.md) adds two connection-local settings to the existing companion lifecycle. The [main architecture](ARCHITECTURE.md) continues to own initialization, attachment, and metadata access. The changes fit the activation and provider components in the [main decomposition](DECOMPOSITION.md).

## SQL entry points

Extend the direct-only activation function to `isa([schema [, prefix [, hide_system]]])`. The third argument accepts integer `0` or `1`. Omission means `0`.

When creating a companion, the first argument names the new attachment and follows the existing alias validation. The second argument sets the public view prefix. The new companion starts with `main` as its stats target.

On an active companion, apply the existing argument validation and update only `hide_system`. The first two values have no effect on the existing companion, and the stats target stays selected.

```sql
-- With information_schema active.
SELECT isa('', '', 1);
SELECT * FROM information_schema.tables;
SELECT isa('', '', 0);
```

Startup creates the companion with system objects visible and `main` selected. Both filter calls update visibility without detaching.

The proposed separate direct-only function `isa_stats_schema(schema)` selects the stats target on an active owned companion. It accepts a text schema name and resolves it against SQLite's attached schema list. Empty text selects `main`. On success it returns `0` and updates only the stats target. Invalid or unavailable targets and calls without an active owned companion report an error.

## State and scan ownership

| Component | Responsibility |
| --- | --- |
| Activation client data | Own the companion identity, visibility flag, and target schema text. Update each setting through its own SQL entry point after validation and a successful ownership check. Release owned text with the activation state. A newly created companion starts with `main` as its target and the supplied or default visibility mode. |
| Companion provider instances | Associate generated helpers with the owned companion so independently created instances keep their existing behavior. Use the activation identity when resolving membership. Reusing an attachment alias alone does not make an application instance a companion helper. |
| Tables and indexes scans | Read the visibility flag when a companion scan starts. Apply `name NOT GLOB 'sqlite_*'` when hiding system objects. Use their existing schema argument resolution. |
| Statistics scans | Resolve one effective schema for schema-specific PRAGMAs and all four catalog counts. An omitted schema for the companion stats helper uses the selected target. Explicit arguments use the existing override rules, including NULL or blank for `main`. The public view inherits the selection by calling the helper without an argument. An unavailable target after detachment follows the existing missing-schema error behavior. |

The settings apply to subsequent scans on the calling connection. Bind the effective target to the result statement so the scan owns the value it uses. Connection-wide measurements stay tied to the calling handle. The full catalog, other companion views, and independent named providers keep their existing schema defaults.

## Statistics query

Within the owned companion, derive the four catalog measurements using SQL over the actual helpers. Qualify the helper names with the owning companion alias and bind one schema parameter to all four calls. The following fragment shows the counts for a companion named `metadata`.

```sql
SELECT 13 AS position, 'tables' AS name, count(*) AS value
FROM metadata."~tables"(:schema)
UNION ALL
SELECT 14, 'views', count(*) FROM metadata."~views"(:schema)
UNION ALL
SELECT 15, 'indexes', count(*) FROM metadata."~indexes"(:schema)
UNION ALL
SELECT 16, 'triggers', count(*) FROM metadata."~triggers"(:schema)
```

Combine these rows with the other measurements via `UNION ALL` and order by position before returning `name, value` and the existing hidden schema value. The counts inherit the helper filters and the caller's authorizer. Keep the existing independent stats provider path self-contained so a manually declared named stats table remains usable without a companion.

## Verification seams

Use distinct header values and object counts in `main` and an attached schema. Check the public view before and after each target update, an explicit helper override, and both visibility-only calls while `aux` stays selected. Compare each catalog count with `count(*)` from its helper for the same schema with either `trusted_schema` setting. Verify failed updates preserve the prior settings, independent connections and named instances stay isolated, and supplied schema and prefix values have no effect on an active companion.
