# Catalog backing module architecture

The project registers the named, read-only `pragma_schema` module in `infoschemaInit` alongside the existing shortcuts. Registration is connection-local and available before startup or explicit activation. A virtual table instance uses the invoking connection's native schema catalog. Independent instances can target different schemas, while the companion's `_catalog` targets `main`.

## Query path

`<alias>.<prefix>main_schema` selects from the local `_catalog` table. The table opens a read cursor on the chosen `sqlite_schema` through SQLite on the same connection. It exposes the established catalog projection and native catalog rowids. The cursor observes the connection's live transaction state and carries its own scan statement. The named module is read-only and declares its instances innocuous so views can use them under either trust setting. Backing reads pass through SQLite's ordinary authorizer.

## Activation path

`infoschemaInitActivate` coordinates existing attachment discovery, ownership, replacement, reset, and cleanup. It calls `infoschemaCreateSchemaSql` to assemble one DDL batch with `_catalog` first and the views afterward. During migration, `infoschemaCreateViewsSql` supplies the view DDL, using the existing ownership-marked `main_schema` definition with its source changed to `_catalog`. Any failure during schema installation enters the common attachment cleanup path.

The existing project architecture continues to govern registration order for current shortcuts, explicit and automatic activation, opt-outs, ownership, and release integration. The catalog query and the activation batch are the changed paths.

[Baseline architecture](../../ARCHITECTURE.md)
