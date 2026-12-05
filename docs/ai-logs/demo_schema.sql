-- DEMO Schema

DROP VIEW IF EXISTS main.views_demo;
DROP VIEW IF EXISTS main.tables_demo;

DROP TABLE IF EXISTS main.functions_demo;
DROP TABLE IF EXISTS main.pragmas_demo;
DROP TABLE IF EXISTS main.collations_demo;
DROP TABLE IF EXISTS main.modules_demo;
DROP TABLE IF EXISTS main.compile_options_demo;
DROP TABLE IF EXISTS main.config_demo;

-- CONFIG

CREATE TABLE main.config_demo (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    property   TEXT COLLATE NOCASE NOT NULL UNIQUE CHECK (length(property) > 0),
    value      ANY
) STRICT;

INSERT INTO main.config_demo(property, value) VALUES ('hide_system', 1);

-- FUNCTIONS

CREATE TABLE main.functions_demo (
    id                  INTEGER PRIMARY KEY AUTOINCREMENT,
    name                TEXT COLLATE NOCASE NOT NULL CHECK (typeof(name) = 'text'),
    builtin             INTEGER NOT NULL CHECK (builtin IN (0, 1)),
    type                TEXT COLLATE NOCASE NOT NULL CHECK (type IN ('a', 's', 'w')),
    enc                 TEXT COLLATE NOCASE NOT NULL CHECK (enc IN ('utf8')),
    narg                INTEGER NOT NULL CHECK (typeof(narg) = 'integer'),
    flags               INTEGER NOT NULL CHECK (typeof(flags) = 'integer' AND flags >= 0),
    determenistic       GENERATED ALWAYS AS (iif(flags & 0x000000800, 'True', 'False')) VIRTUAL,
    directonly          GENERATED ALWAYS AS (iif(flags & 0x000080000, 'True', 'False')) VIRTUAL,
    subtype             GENERATED ALWAYS AS (iif(flags & 0x000100000, 'True', 'False')) VIRTUAL,
    innocuous           GENERATED ALWAYS AS (iif(flags & 0x000200000, 'True', 'False')) VIRTUAL
);

INSERT INTO main.functions_demo(id, name, builtin, type, enc, narg, flags)
SELECT rowid AS id, name, builtin, type, enc, narg, flags
FROM pragma_function_list
ORDER BY builtin, name, narg;

-- PRAGMAS

CREATE TABLE main.pragmas_demo (
    name TEXT PRIMARY KEY COLLATE NOCASE NOT NULL CHECK (length(name) > 0)
) WITHOUT ROWID, STRICT;

INSERT INTO main.pragmas_demo(name)
SELECT name FROM pragma_pragma_list ORDER BY name;

-- COLLATIONS

CREATE TABLE main.collations_demo (
    name TEXT PRIMARY KEY COLLATE NOCASE NOT NULL CHECK (length(name) > 0)
) WITHOUT ROWID, STRICT;

INSERT INTO main.collations_demo(name)
SELECT name FROM pragma_collation_list ORDER BY name;

-- MODULES

CREATE TABLE main.modules_demo (
    name TEXT PRIMARY KEY COLLATE NOCASE NOT NULL CHECK (length(name) > 0)
) WITHOUT ROWID, STRICT;

INSERT INTO main.modules_demo(name)
SELECT name
FROM pragma_module_list
WHERE name NOT GLOB 'pragma_*'
ORDER BY name;

-- COMPILE OPTIONS

CREATE TABLE main.compile_options_demo (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    name       TEXT COLLATE NOCASE NOT NULL UNIQUE CHECK (length(name) > 0),
    value      ANY
) STRICT;

INSERT INTO main.compile_options_demo(id, name, value)
SELECT
    id,
    iif(pos, substr(name, 1, pos - 1), name) AS name,
    iif(pos, substr(name, pos + 1), NULL) AS value
FROM (
    SELECT rowid AS id, compile_options AS name, instr(compile_options, '=') AS pos
    FROM pragma_compile_options
) AS raw;

-- TABLES

CREATE VIEW main.tables_demo AS
    SELECT p.name, p.type, p.ncol, p.wr, p.strict, s.sql
    FROM pragma_table_list AS p
    JOIN main.sqlite_schema AS s
    ON p.name = s.name
    WHERE p.schema = 'main'
      AND s.type = 'table' 
      AND (
          EXISTS (
              SELECT 1 FROM main.config_demo AS c
              WHERE c.property = 'hide_system'
                AND CAST(value AS INTEGER) = 0
          )
          OR s.name NOT GLOB 'sqlite_*'
      )
    ORDER BY p.type, p.name;

-- VIEWS

CREATE VIEW main.views_demo AS
	SELECT p.name, p.type, p.ncol, p.wr, p.strict, s.sql
	FROM pragma_table_list AS p
	JOIN main.sqlite_schema AS s
	ON p.name = s.name
	WHERE p.schema = 'main' AND s.type = 'view' 
	ORDER BY p.type, p.name;
