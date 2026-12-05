# Companion view and helper reference queries

These independent comparison queries describe plain scans of the named companion views on the same connection. Run them with the same attachments and module registrations as the view query. SQLite can register a table-valued PRAGMA adapter when first prepared, so stabilize those registrations before comparing module rows or statistics. The inventory providers use native PRAGMA statements. The [specification](../SPEC.md) defines the sources, declarations, and argument rules.

For a custom companion alias, substitute that alias for `information_schema` in config-table references. The reference queries use the current setting.

## Companion column metadata

Both statements return the same seven visible columns in the same order for an existing table named `example` in `aux`.

```sql
PRAGMA aux.table_xinfo('example');
SELECT * FROM information_schema."~table_xinfo"('aux', 'example');
```

Omitted arguments, SQL NULL and blank text use the schema and table defaults.

```sql
PRAGMA main.table_xinfo('sqlite_schema');
SELECT * FROM information_schema."~table_xinfo"();
SELECT * FROM information_schema."~table_xinfo"(NULL, '');
```

## main_schema

```sql
SELECT rowid, type, name, tbl_name, sql
FROM main.sqlite_schema
ORDER BY type, tbl_name, name;
```

## databases

```sql
SELECT seq, name, file
FROM pragma_database_list
ORDER BY seq;
```

## tables

```sql
SELECT p.name, p.type, p.ncol, p.wr, p.strict, s.sql
FROM information_schema.pragma_table_list() AS p
JOIN main.sqlite_schema AS s ON (s.type, s.name) = ('table', p.name)
WHERE p.schema = 'main' COLLATE NOCASE
  AND ((SELECT value FROM information_schema."~config" WHERE property = 'hide_system') IN (0, '0')
       OR p.name NOT GLOB 'sqlite_*')
ORDER BY p.name;
```

## views

```sql
SELECT p.name, p.type, p.ncol, p.wr, p.strict, s.sql
FROM information_schema.pragma_table_list() AS p
JOIN main.sqlite_schema AS s ON (s.type, s.name) = ('view', p.name)
WHERE p.schema = 'main' COLLATE NOCASE
  AND ((SELECT value FROM information_schema."~config" WHERE property = 'hide_system') IN (0, '0')
       OR p.name NOT GLOB 'sqlite_*')
ORDER BY p.name;
```

## tables_columns

```sql
SELECT t.name AS table_name, c.cid, c.name, c.type, c."notnull", c.dflt_value, c.pk, c.hidden
FROM information_schema."~tables"('main') AS t
JOIN pragma_table_xinfo(t.name, 'main') AS c;
```

## views_columns

```sql
SELECT v.name AS view_name, c.cid, c.name, c.type, c."notnull", c.dflt_value, c.pk, c.hidden
FROM information_schema."~views"('main') AS v
JOIN pragma_table_xinfo(v.name, 'main') AS c;
```

## indexes

```sql
SELECT name, tbl_name, sql
FROM main.sqlite_schema
WHERE type = 'index'
  AND ((SELECT value FROM information_schema."~config" WHERE property = 'hide_system') IN (0, '0')
       OR name NOT GLOB 'sqlite_*')
ORDER BY tbl_name, name;
```

## triggers

```sql
SELECT name, sql
FROM main.sqlite_schema
WHERE type = 'trigger'
ORDER BY name;
```

## functions

```sql
SELECT name, builtin, type, enc, narg, flags
FROM pragma_function_list
ORDER BY builtin, name, narg;
```

## collations

```sql
SELECT seq, name
FROM pragma_collation_list
ORDER BY seq;
```

## modules

```sql
SELECT name
FROM pragma_module_list
WHERE name NOT GLOB 'pragma_*'
ORDER BY name;
```

## pragmas

```sql
SELECT name
FROM pragma_pragma_list
ORDER BY name;
```

## compile_options

```sql
SELECT
    iif(sep = 0, raw, substr(raw, 1, sep - 1)) AS name,
    iif(sep = 0, '', substr(raw, sep + 1)) AS value
FROM (
    SELECT compile_options AS raw, instr(compile_options, '=') AS sep
    FROM pragma_compile_options
)
ORDER BY name;
```

## stats

The ordinal is internal. Only `name` and `value` are visible. The unary plus on `value` keeps its storage class and gives the result expression no type affinity. See [SQLite expression affinity](https://sqlite.org/datatype3.html#affinity_of_expressions).

```sql
WITH measurements(position, name, value) AS (
    VALUES
        (1,  'sqlite_version',       sqlite_version()),
        (2,  'source_id',            sqlite_source_id()),
        (3,  'schema_version',       (SELECT schema_version FROM pragma_schema_version)),
        (4,  'application_id',       (SELECT application_id FROM pragma_application_id)),
        (5,  'user_version',         (SELECT user_version FROM pragma_user_version)),
        (6,  'journal_mode',         (SELECT journal_mode FROM pragma_journal_mode)),
        (7,  'databases',           (SELECT count(*) FROM pragma_database_list)),
        (8,  'functions_distinct',  (SELECT count(DISTINCT name) FROM pragma_function_list)),
        (9,  'collations',          (SELECT count(*) FROM pragma_collation_list)),
        (10, 'modules',             (SELECT count(*) FROM pragma_module_list WHERE name NOT GLOB 'pragma_*')),
        (11, 'pragmas',             (SELECT count(*) FROM pragma_pragma_list)),
        (12, 'compile_options',     (SELECT count(*) FROM pragma_compile_options)),
        (13, 'tables',              (SELECT count(*) FROM main.sqlite_schema WHERE type='table'
             AND ((SELECT value FROM information_schema."~config" WHERE property = 'hide_system') IN (0, '0')
                  OR name NOT GLOB 'sqlite_*'))),
        (14, 'views',               (SELECT count(*) FROM main.sqlite_schema WHERE type='view'
             AND ((SELECT value FROM information_schema."~config" WHERE property = 'hide_system') IN (0, '0')
                  OR name NOT GLOB 'sqlite_*'))),
        (15, 'indexes',             (SELECT count(*) FROM main.sqlite_schema WHERE type='index'
             AND ((SELECT value FROM information_schema."~config" WHERE property = 'hide_system') IN (0, '0')
                  OR name NOT GLOB 'sqlite_*'))),
        (16, 'triggers',            (SELECT count(*) FROM main.sqlite_schema WHERE type='trigger'))
)
SELECT name, +value AS value
FROM measurements
ORDER BY position;
```

## Companion relation helpers

The [tables](#tables) and [views](#views) queries show the columns of `"~tables"` and `"~views"`. To compare a helper scan of an attached schema, change both the catalog qualifier and the `p.schema` value. Qualify the PRAGMA adapter and the config table with the alias of the owning companion. Compare the table helper with `ORDER BY p.type, p.name` and the view helper with `ORDER BY p.name`.
