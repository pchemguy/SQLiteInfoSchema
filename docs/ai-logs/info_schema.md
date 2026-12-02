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

