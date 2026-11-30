---
urls:
    - "<CONVERSATION_URL>"
---

> [!IMPORTANT]
>
> **Historical exploration transcript.** This document is retained for provenance and is not authoritative for current behavior or agent instructions.

## Project description

> [!NOTE] Prompt
>
> 

Help me develop the project briefly described in project instructions using $sdd-manager.

Include in scope SQL shortcuts described below.

### Desired SQL shortcuts (virtual tables)

#### databases

```sql
SELECT * FROM pragma_database_list AS database_list;
```

#### tables

```sql
SELECT name, sql
FROM sqlite_master
WHERE type = 'table' AND (name NOT LIKE 'sqlite_%')
ORDER BY table_name;
```

#### views

```sql
SELECT name, sql
FROM sqlite_master
WHERE type = 'view'
ORDER BY name;
```

#### indexes

```sql
SELECT name, tbl_name, sql
FROM sqlite_master
WHERE type = 'index'
ORDER BY tbl_name, name;
```

#### triggers

```sql
SELECT name, sql
FROM sqlite_master
WHERE type = 'trigger'
ORDER BY name;
```

#### funcs

```sql
SELECT * FROM pragma_function_list ORDER BY builtin, name, narg;
```

#### colls

```sql
SELECT * FROM pragma_collation_list AS collations ORDER BY seq;
```

#### mods

```sql
SELECT * FROM pragma_module_list AS modules ORDER BY name;
```

#### pragmas

```sql
SELECT * FROM pragma_pragma_list AS pargmas ORDER BY name;
```

#### comps

```sql
SELECT option ->> 0 AS name, coalesce(option ->> 1, '') AS value
FROM (
    SELECT json('["' || replace(compile_options, '=', '", "') || '"]') AS option
    FROM pragma_compile_options
) AS compile_options
ORDER BY name;
```

#### stats

```sql
SELECT 'sqlite_version' AS name, sqlite_version() AS value
UNION ALL
SELECT 'source_id' AS name, sqlite_source_id() AS value
UNION ALL
SELECT 'schema_version' AS name, schema_version AS value FROM pragma_schema_version
UNION ALL
SELECT 'application_id' AS name, application_id AS value FROM pragma_application_id
UNION ALL
SELECT 'user_version' AS name, user_version AS value FROM pragma_user_version
UNION ALL
SELECT 'journal_mode' AS name, journal_mode AS value FROM pragma_journal_mode
UNION ALL
SELECT 'database_count' AS name, count(*) AS value FROM pragma_database_list
UNION ALL
SELECT 'function_count' AS name, count(*) AS value FROM (SELECT DISTINCT name FROM pragma_function_list)
UNION ALL
SELECT 'collation_count' AS name, count(*) AS value FROM pragma_collation_list
UNION ALL
SELECT 'module_count' AS name, count(*) AS value FROM pragma_module_list
UNION ALL
SELECT 'pragma_count' AS name, count(*) AS value FROM pragma_pragma_list
UNION ALL
SELECT 'compile_option_count' AS name, count(*) AS value FROM pragma_compile_options
UNION ALL
SELECT 'table_count' AS name, count(name) AS value
    FROM sqlite_master WHERE type = 'table' AND (name NOT LIKE 'sqlite_%')
UNION ALL
SELECT 'view_count' AS name, count(name) AS value
    FROM sqlite_master WHERE type = 'view'
UNION ALL
SELECT 'index_count' AS name, count(name) AS value
    FROM sqlite_master WHERE type = 'index'
UNION ALL
SELECT 'trigger_count' AS name, count(name) AS value
    FROM sqlite_master WHERE type = 'trigger'
;
```


<AI RESPONSE>
