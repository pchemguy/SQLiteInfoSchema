# SQLite Info Schema Extension

SQLite Info Schema exposes live SQLite metadata to a SQL client on the same connection. It is built into the SQLite amalgamation and registers one read-only virtual table module, `infoschema_helper`, and the activation function `isa()`.

- Use `infoschema_helper()` or `infoschema_helper('aux')` to read a complete catalog directly. Named instances can expose typed catalogs, native inventories, or statistics.
- Call `isa()` to create the in-memory companion if the connection has none. A default build does this at connection open. Its views describe `main`, the querying connection, and the build. Schema-aware backing tables also accept an explicit schema.
- Stored views and triggers can use a named instance in their own schema with either value of `trusted_schema`. SQLite applies its authorization rules to the underlying metadata reads.

```sql
SELECT isa();
SELECT name, narg FROM information_schema.functions WHERE name = 'abs';
SELECT rowid, type, name, tbl_name, sql FROM infoschema_helper();
```

The [SQL specification](SPEC.md) defines the view and provider mappings, arguments, and results. The [architecture](ARCHITECTURE.md) and [component decomposition](DECOMPOSITION.md) describe their implementation. See the [README](../../README.md) for user setup and examples.
