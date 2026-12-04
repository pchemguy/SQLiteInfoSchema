# Companion configuration component design

The [main decomposition](../../DECOMPOSITION.md) supplies the connection, provider, and cursor model. The [feature brief](FEATURE.md) adds a writable installation-local setting for the catalog scans.

## Configuration storage and setup

The activated companion owns the ordinary SQL table `"~config"`. The table name has the same spelling under every companion alias and view prefix. The following definition uses the default alias.

```sql
CREATE TABLE information_schema."~config" (
    property TEXT PRIMARY KEY ON CONFLICT REPLACE,
    value ANY NOT NULL,
    CHECK (
        property <> 'hide_system'
        OR (typeof(value) = 'integer' AND value IN (0, 1))
    )
) STRICT;
```

Applications set or replace the property with an ordinary `INSERT` into the active companion. SQLite owns the rows and their transaction state. The missing property represents the default, so installation creates an empty table.

`infoschemaCreateSchemaSql` creates the table in the same setup batch before the helpers and public views. Config creation is covered by the activator's existing success, failure cleanup, and caller-transaction handling. The activation state continues to record attachment identity. Config values reside in the attachment.

## Provider collaboration

| Component | Responsibility |
| --- | --- |
| Companion setup and catalog constructor | Extend the existing companion token association from `"~stats"` to the generated `"~tables"` and `"~indexes"` instances. The token associates these instances with the active companion alias. |
| Companion table and index scans | Resolve the target schema as today. Generate the scan with a scalar subquery that reads `hide_system` from the companion alias and apply the result in SQL. The cursor owns the resulting statement, and each new scan reads the value visible to that statement. |
| Independent table and index scans | Use the existing fixed system-object predicate. Independent providers continue to read the selected schema's catalog directly. |
| Companion stats | Use the existing `UNION ALL` query over helper counts for the selected schema. Those helper scans supply the filtered rows and their counts. |
| Public views | Continue to use the local named helpers with `main` as the catalog target. The setting affects their table and index rows and the matching stats counts through those providers. |

For a companion named `metadata` and a scan targeting `aux`, the catalog comes from `aux.sqlite_schema`. The scan qualifies the setting with the escaped companion alias.

```sql
AND (
    (SELECT value FROM "metadata"."~config" WHERE property = 'hide_system') IS 0
    OR name NOT GLOB 'sqlite_*'
)
```

The index scan uses the same predicate. Reading a plain table through the scan preserves the existing SQL authorization and transaction handling. The application-visible write surface is the config table, and the virtual-table providers remain read-only.
