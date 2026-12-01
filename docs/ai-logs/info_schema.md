```sql
DROP VIEW IF EXISTS temp.compile_options;
DROP VIEW IF EXISTS temp.functions;

CREATE VIEW temp.compile_options(name, value) AS
SELECT
    iif(sep = 0, raw, substr(raw, 1, sep - 1)) AS name,
    iif(sep = 0, '',  substr(raw, sep + 1)) AS value
FROM (
    SELECT compile_options AS raw, instr(compile_options, '=') AS sep
    FROM pragma_compile_options
)
ORDER BY name;

CREATE VIEW temp.functions(name, builtin, type, enc, narg, flags) AS
SELECT name, builtin, type, enc, narg, flags
FROM pragma_function_list
ORDER BY builtin, name, narg;

```