# Design for live visibility and stats schema selection

The [feature brief](FEATURE.md) adds two connection-local settings to the existing companion lifecycle. The [main architecture](ARCHITECTURE.md) continues to own initialization, attachment, and metadata access. The changes fit the activation and provider components in the [main decomposition](DECOMPOSITION.md).

## SQL entry point

Extend the direct-only activation function to `isa([name [, prefix [, hide_system [, stats_schema]]]])`. The two existing text arguments keep their validation and meaning. The optional third argument accepts integer `0` or `1`. Omission means `0`. The optional fourth argument is the text name of a schema available on the connection. An empty fourth argument selects `main`.

```sql
SELECT isa('', '', 1, 'aux');
SELECT * FROM information_schema.stats;
SELECT isa('', '', 0, 'main');
```

On an active companion, a successful call updates the visibility flag and any supplied stats target. The attachment alias and public view prefix remain as created. An omitted stats target preserves the current target on an active companion and selects `main` when creating a companion. Startup creates the companion with system objects visible and `main` selected. Validate the complete request before applying either setting. An unavailable explicit target causes an error and preserves the previous settings.

## State and scan ownership

| Component | Responsibility |
| --- | --- |
| Activation client data | Own the companion identity, visibility flag, and target schema text. Replace settings together after validation and successful ownership lookup or creation. Release owned text with the activation state. A newly created companion starts from creation defaults and supplied options. |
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

Use distinct header values and object counts in `main` and an attached schema. Check the public view before and after each target update, an explicit helper override, and both visibility modes. Compare each catalog count with `count(*)` from its helper for the same schema with either `trusted_schema` setting. Verify failed updates preserve the prior settings, independent connections and named instances stay isolated, and repeated activation keeps the companion alias and view prefix.
