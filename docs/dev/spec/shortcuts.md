# Shortcut reference queries

Each statement gives the result of a plain scan of the named shortcut on the same connection. The select list defines the visible column names and order. The [specification](../SPEC.md) defines declared types, cursor behavior, and acceptance.

## main_sqlite_schema

```sql
SELECT rowid, type, name, tbl_name, sql
FROM main.sqlite_schema
WHERE name NOT GLOB 'sqlite_*'
ORDER BY type, tbl_name, name;
```

## is__databases

```sql
SELECT seq, name, file
FROM pragma_database_list;
```

## is__tables

```sql
SELECT name, sql
FROM main.sqlite_schema
WHERE type = 'table' AND name NOT GLOB 'sqlite_*'
ORDER BY name;
```

## is__views

```sql
SELECT name, sql
FROM main.sqlite_schema
WHERE type = 'view'
ORDER BY name;
```

## is__indexes

```sql
SELECT name, tbl_name, sql
FROM main.sqlite_schema
WHERE type = 'index'
ORDER BY tbl_name, name;
```

## is__triggers

```sql
SELECT name, sql
FROM main.sqlite_schema
WHERE type = 'trigger'
ORDER BY name;
```

## is__functions

```sql
SELECT name, builtin, type, enc, narg, flags
FROM pragma_function_list
ORDER BY builtin, name, narg;
```

## is__collations

```sql
SELECT seq, name
FROM pragma_collation_list
ORDER BY seq;
```

## is__modules

```sql
SELECT name
FROM pragma_module_list
ORDER BY name;
```

## is__pragmas

```sql
SELECT name
FROM pragma_pragma_list
ORDER BY name;
```

## is__compile_options

```sql
WITH options(raw, separator) AS (
    SELECT compile_options, instr(compile_options, '=')
    FROM pragma_compile_options
)
SELECT CASE separator WHEN 0 THEN raw ELSE substr(raw, 1, separator - 1) END AS name,
       CASE separator WHEN 0 THEN '' ELSE substr(raw, separator + 1) END AS value
FROM options
ORDER BY name;
```

## is__stats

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
        (7,  'database_count',       (SELECT count(*) FROM pragma_database_list)),
        (8,  'function_count',       (SELECT count(*) FROM (SELECT DISTINCT name FROM pragma_function_list))),
        (9,  'collation_count',      (SELECT count(*) FROM pragma_collation_list)),
        (10, 'module_count',         (SELECT count(*) FROM pragma_module_list)),
        (11, 'pragma_count',         (SELECT count(*) FROM pragma_pragma_list)),
        (12, 'compile_option_count', (SELECT count(*) FROM pragma_compile_options)),
        (13, 'table_count',          (SELECT count(*) FROM main.sqlite_schema
                                      WHERE type = 'table' AND name NOT GLOB 'sqlite_*')),
        (14, 'view_count',           (SELECT count(*) FROM main.sqlite_schema WHERE type = 'view')),
        (15, 'index_count',          (SELECT count(*) FROM main.sqlite_schema WHERE type = 'index')),
        (16, 'trigger_count',        (SELECT count(*) FROM main.sqlite_schema WHERE type = 'trigger'))
)
SELECT name, +value AS value
FROM measurements
ORDER BY position;
```
