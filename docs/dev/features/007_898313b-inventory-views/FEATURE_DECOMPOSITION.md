# Inventory-view components

| Component | Responsibility |
| --- | --- |
| Public virtual tables | Register the names in the [SQL contract](FEATURE-SPEC.md). Reuse the registry's PRAGMA queries, compile-option normalization and innocuous constructor. |
| Companion schema activation | Create `main_schema` and the six inventory views in one private attachment. Normalize a requested `is__` prefix case-insensitively by removing the final underscore before comparing or saving the prefix. Apply the effective prefix to view names and quote the schema and complete view identifiers. Each inventory view selects from its matching unqualified eponymous source. |
| Attachment ownership | Retain the existing ownership marker on `main_schema`. Publish the successful attachment identity only after creating the full set. Reuse the existing error reporting and cleanup path on any failed view creation. |
| Caller transaction boundary | Commit only the new private attachment's initial schema when activation runs inside a caller transaction or savepoint. Leave caller writes and savepoints under SQLite transaction control. |

Registration precedes activation on open. Both startup and manual activation use the same schema creation path.
