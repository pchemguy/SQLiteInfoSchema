```sql
-- main_sqlite_schema
SELECT rowid, type, name, tbl_name, sql
FROM main.sqlite_schema
WHERE name NOT GLOB 'sqlite_*'
ORDER BY type, tbl_name, name;
```

```sql
DROP VIEW IF EXISTS temp.functions;
DROP VIEW IF EXISTS temp.modules;
DROP VIEW IF EXISTS temp.collations;
DROP VIEW IF EXISTS temp.pragmas;
DROP VIEW IF EXISTS temp.databases;
DROP VIEW IF EXISTS temp.compile_options;

CREATE VIEW temp.functions(name, builtin, type, enc, narg, flags) AS
SELECT name, builtin, type, enc, narg, flags
FROM pragma_function_list
ORDER BY builtin, name, narg;

CREATE VIEW temp.modules(name) AS
SELECT name FROM pragma_module_list ORDER BY name;

CREATE VIEW temp.collations(seq, name) AS
SELECT seq, name FROM pragma_collation_list ORDER BY seq;

CREATE VIEW temp.pragmas(name) AS
SELECT name FROM pragma_pragma_list ORDER BY name;

CREATE VIEW temp.databases(seq, name, file) AS
SELECT seq, name, file FROM pragma_database_list ORDER BY seq;

CREATE VIEW temp.compile_options(name, value) AS
SELECT
    iif(sep = 0, raw, substr(raw, 1, sep - 1)) AS name,
    iif(sep = 0, '',  substr(raw, sep + 1)) AS value
FROM (
    SELECT compile_options AS raw, instr(compile_options, '=') AS sep
    FROM pragma_compile_options
)
ORDER BY name;
```


Open a feature campaign to define `infoschemaInitActivate` C function before `infoschemaInit`to perform additional activation via a DIRECTONLY SQL function

```
SELECT isa(information_schema_name="information_schema", information_schema_prefix='');
```

`infoschemaInitActivate` must use standard SQLite conventions/features for returning execution status code and textual message.

Both `isa` args are optional SQL_TEXT and both, if provided, must be valid for use as unquoted SQLite identifiers or empty strings. `information_schema_name` may not match a reserved SQLite keyword, except 'NULL' (case insensitive). Both values are stored by `infoschemaInitActivate` in module variables available to `infoschemaInitActivate` on repeated calls (the first call or a call after a reset will access the default values). When `information_schema_name` is a string len>1, its value is used instead of the default "information_schema" to attach in-memory information schema. When `information_schema_prefix` is a string len>1, its value is used as a prefix in all "information_schema" identifiers.  

When `infoschemaInitActivate` is called, it must:

1. check if saved `information_schema_name` corresponds to an attached db (`SELECT name FROM pragma_database_list WHERE name = ?`); if not, proceed to activation.
2. check if new `information_schema_name` = 'NULL', case insensitively; if yes, this value is not stored, but attached information schema is dropped and stored `information_schema_name` and `information_schema_prefix` are reset to defaults.
3. check if both new `information_schema_name` and `information_schema_prefix` are blank or match the old values (two independent checks); if yes, the call is a no-op.
4. drop existing information schema, set `information_schema_name` and `information_schema_prefix` to new values, proceed to activation.

Define compiler param `SQLITE_ENABLE_INFOSCHEMA_AUTOACTIVATE`. It should be used to include a conditional call to `infoschemaInitActivate` inside `infoschemaInit`. Not defined by default. If defined, information schema is automatically activated with default name/prefix during extension activation.

Let's begin `information_schema` schema with:

```sql
CREATE VIEW info_name."info_prefix_main_schema" AS
SELECT * FROM main_sqlite_schema;
```

Note, replace `info_name` and `info_prefix_` placeholders with actual values.
