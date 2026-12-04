# Design for live visibility and helper-backed stats

The [feature brief](FEATURE.md) adds connection-local visibility to the existing companion lifecycle and derives catalog statistics from the companion helpers. The [main architecture](../../ARCHITECTURE.md) continues to own initialization, attachment, and metadata access. The changes fit the activation and provider components in the [main decomposition](../../DECOMPOSITION.md).

## SQL entry point

Extend the direct-only activation function to `isa([name [, prefix [, hide_system]]])`. The third argument accepts integer `0` or `1`. Omission means `0`.

When creating a companion, the first argument names the information schema attachment and follows the existing alias validation. The second argument sets the public view prefix.

On an active companion, apply the existing argument validation and update only `hide_system`. The first two values have no effect on the existing companion.

```sql
-- With information_schema active.
SELECT isa('', '', 1);
SELECT * FROM information_schema.tables;
SELECT isa('', '', 0);
```

Startup creates the companion with system objects visible. Both filter calls update visibility without detaching.

## State and scan ownership

| Component | Responsibility |
| --- | --- |
| Activation client data | Own the companion identity and visibility flag. Apply the requested mode after validation and a successful ownership check or creation. |
| Companion provider instances | Associate generated helpers with the owned companion so independently created instances keep their existing behavior. Use the activation identity when resolving membership. Reusing an attachment alias alone does not make an application instance a companion helper. |
| Tables and indexes scans | Read the visibility flag when a companion scan starts. Apply `name NOT GLOB 'sqlite_*'` when hiding system objects. Use their existing schema argument resolution. |
| Statistics scans | Resolve one effective schema for schema-specific PRAGMAs and all four catalog counts. The public view calls the helper without an argument and always uses `main`. Direct helper calls retain their existing schema argument and the `main` default. |

The visibility mode applies to subsequent scans on the calling connection. Bind the effective schema to the stats result statement. All schema-aware public companion views call their helpers without a schema argument and use `main`, regardless of the companion's alias or view prefix. The inventory views read the calling connection. Standalone named providers retain their existing defaults and overrides.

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

Use distinct header values and objects in `main` and an attached schema. Check that all schema-aware public views use `main` and explicit helper calls read the attached schema under both visibility modes. Compare each catalog count with `count(*)` from its helper for the same schema with either `trusted_schema` setting. Verify failed calls preserve the prior visibility mode, independent connections and named instances stay isolated, and supplied schema and prefix values have no effect on an active companion.
