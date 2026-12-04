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

CREATE VIEW info_name.info_prefix_functions(name, builtin, type, enc, narg, flags) AS
SELECT name, builtin, type, enc, narg, flags
FROM pragma_function_list
ORDER BY builtin, name, narg;

CREATE VIEW info_name.info_prefix_modules(name) AS
SELECT name FROM pragma_module_list 
WHERE name NOT GLOB 'is__*'
ORDER BY name;

CREATE VIEW info_name.info_prefix_collations(seq, name) AS
SELECT seq, name FROM pragma_collation_list ORDER BY seq;

CREATE VIEW info_name.info_prefix_pragmas(name) AS
SELECT name FROM pragma_pragma_list ORDER BY name;

CREATE VIEW info_name.info_prefix_databases(seq, name, file) AS
SELECT seq, name, file FROM pragma_database_list ORDER BY seq;

CREATE VIEW info_name.info_prefix_compile_options(name, value) AS
SELECT
    iif(sep = 0, raw, substr(raw, 1, sep - 1)) AS name,
    iif(sep = 0, '',  substr(raw, sep + 1)) AS value
FROM (
    SELECT compile_options AS raw, instr(compile_options, '=') AS sep
    FROM pragma_compile_options
)
ORDER BY name;
```


```sql
CREATE VIEW info_name.info_prefix_tables AS
SELECT name, sql
FROM is__main_sqlite_schema
WHERE type='table' AND name NOT GLOB 'sqlite_*'
ORDER BY name

CREATE VIEW info_name.info_prefix_views AS
SELECT name, sql
FROM is__main_sqlite_schema
WHERE type='view'
ORDER BY name

CREATE VIEW info_name.info_prefix_indexes AS
SELECT name, tbl_name, sql
FROM is__main_sqlite_schema
WHERE type='index' AND name NOT GLOB 'sqlite_*'
ORDER BY tbl_name, name

CREATE VIEW info_name.info_prefix_triggers AS
SELECT name, sql
FROM is__main_sqlite_schema
WHERE type='trigger'
ORDER BY name
```
