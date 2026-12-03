# Catalog backing module specification

## Named catalog instances

Register the exact name `pragma_schema` once on each connection through `infoschemaInit`. Its name has no prefix. The module is available when automatic activation is skipped or compiled out. It supports read-only named catalog instances.

```sql
CREATE VIRTUAL TABLE temp.primary_catalog USING pragma_schema;
CREATE VIRTUAL TABLE temp.aux_catalog USING pragma_schema(aux);
```

The optional argument is one SQLite identifier or a quoted schema name. An omitted argument, a bare case-insensitive `NULL` token, or an empty or whitespace-only string selects `main`. A quoted nonblank name denotes that literal schema name. For example, `USING pragma_schema('NULL')` can select an attachment named `NULL`. Preserve spaces and other characters in nonblank quoted names. Reject malformed or extra arguments at creation or connection. The argument identifies a schema on the current connection. If the schema is unavailable at scan time, the scan returns a SQLite error. Module arguments are interpreted as data and do not accept SQL expressions or PRAGMA names.

Each instance returns `rowid INTEGER`, `type TEXT`, `name TEXT`, `tbl_name TEXT`, and `sql TEXT`, in that column order. Its plain scan matches this query with the source schema substituted as a quoted identifier.

```sql
SELECT rowid, type, name, tbl_name, sql
FROM main.sqlite_schema
ORDER BY type, tbl_name, name;
```

The visible `rowid` is the native catalog rowid. Preserve SQL NULLs and include internal entries such as automatic indexes. A scan reads live rows visible in its connection and transaction. Independently open cursors retain their own positions. Read authorizer errors remain observable, and a later permitted scan can proceed. SQLite rejects row writes. The module works in views with `trusted_schema` set to either value.

## Companion activation

For the configured attachment alias, create `_catalog` with the default source before installing the companion views. The table name is fixed within the companion. Apply the effective prefix to `main_schema` and preserve its ownership marker. The view selects the same five columns from its local `_catalog` and orders a plain scan by `type, tbl_name, name`. The view's source is `main` for both default and custom activation aliases.

Preserve the existing activation contract for aliases, prefixes, read-only main databases, startup opt-outs, reconfiguration, caller transactions and savepoints, ownership, failure cleanup, and reset. In particular, successful creation at a free alias inside an open caller transaction preserves the backing table and its views when that caller transaction is rolled back. If either backing-table creation or view creation fails, use existing cleanup rules and leave no successful ownership record for the failed activation.

Existing `is__*` shortcuts and the remaining companion view bindings keep their public contracts. `pragma_schema` is a new registration visible in the native module registry and in the module inventory under its existing filter. Registry-dependent counts reflect the resulting inventory.

[Baseline SQL contract](../../SPEC.md) · [Feature components](FEATURE_DECOMPOSITION.md)
