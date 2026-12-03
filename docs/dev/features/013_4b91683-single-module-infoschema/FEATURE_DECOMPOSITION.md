# Catalog backing module components

| Component | Responsibility |
| --- | --- |
| `infoschemaInit` | Register the named module once per connection before calling the shared automatic activator. Keep the existing shortcut registration loop and first-error propagation. |
| Named module `xCreate` and `xConnect` | Interpret the optional module argument as one schema name. Reuse shared initialization for declaration and innocuous configuration. Each instance owns its query or normalized source name and releases it on disconnect or drop. |
| Catalog scan | Use the existing statement-backed cursor behavior. Prepare a quoted schema-qualified catalog read on the invoking handle, pass SQLite values through, and finalize each scan's statement on rescan and close. A source schema is resolved when the scan runs. |
| `infoschemaNewViewSql` | Emit the same unqualified ownership marker used for attachment identification, with the view selecting the explicit catalog projection from `_catalog`. |
| `infoschemaCreateSchemaSql` | Generate the companion catalog table DDL, then append the view DDL from `infoschemaCreateViewsSql`. Hand the complete batch to the activation coordinator. Propagate allocation or SQL construction failure using the existing activation error path. |
| `infoschemaInitActivate` | Orchestrate attachment state and SQL execution for both callers. Treat the catalog table and the views as one installation for ownership, new-attachment transaction completion, and failure cleanup. |

## Module state

The immutable declaration describes the same five columns as the existing catalog shortcut. Each instance retains its own source configuration. The existing eponymous shortcuts retain their static query definitions. Shared scan callbacks may read the same instance query interface for both kinds of table. Each scan owns its statement independently of the table instance and other scans.

The source is a single module argument. Decode a valid name token as data and escape the resulting name with SQLite's identifier quoting when building the catalog statement. Use the existing authorizer and SQLite result codes for backing reads. The install batch uses the existing checked companion alias and prefix. It creates `_catalog` at a fixed name and applies the configured prefix to `main_schema`.

[Feature architecture](FEATURE_ARCHITECTURE.md) · [Baseline component decomposition](../../DECOMPOSITION.md)
