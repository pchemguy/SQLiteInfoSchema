# Inventory-view components

| Component | Responsibility |
| --- | --- |
| Inventory virtual tables | Register the inventory names in [FEATURE.md](FEATURE.md). Reuse the registry's PRAGMA queries, compile-option normalization and innocuous constructor. |
| Companion schema activation | Create `main_schema` and the six inventory views in one private attachment. Apply the saved prefix to view names and quote the schema and complete view identifiers. Each view uses the matching unqualified eponymous source. When its generated name collides with that source, select through a distinct internal registration of the same inventory definition. Allocate internal names ending in `_source`, outside the set of possible generated view names. |
| Attachment ownership | Retain the existing ownership marker on `main_schema`. Publish the successful attachment identity only after creating the full set. Reuse the existing error reporting and cleanup path on any failed view creation. |
| Caller transaction boundary | Commit only the new private attachment's initial schema when activation runs inside a caller transaction or savepoint. Leave caller writes and savepoints under SQLite transaction control. |

Registration precedes activation on open. Both startup and manual activation use the same schema creation path.
