# Exploratory notes

- **Project baseline.** Development is starting fresh in this repository. [SQLiteInfoSchemaV1](https://github.com/pchemguy/SQLiteInfoSchemaV1) is available for selective reuse. Keep these notes current as questions and decisions emerge. Use them as input when the user initiates the SDD Manager greenfield workflow.
- **Helper tables.** Replace V1's schema-local `~*` virtual tables. During activation, `infoschemaInitActivate()` registers a connection-local eponymous-only module named `infoschema_*` for each necessary helper. Each helper declares `SQLITE_VTAB_INNOCUOUS` in `xConnect` so views can use it with `trusted_schema=OFF`.
- **Public views.** Create the views in the activated schema. Live inventories use unqualified helper names. The optional suffix is appended to each public view name and leaves the helper name fixed. For example, `meta.functions_info` could read from `infoschema_functions`.
- **Manual activation.** Keep `isa(schema, suffix)`. Each argument independently accepts omission, SQL `NULL`, or `''` for its default. The default schema is `information_schema` and the default suffix is empty. Thus `isa(NULL, '_info')` selects the default schema with a suffix, and `isa('meta')` selects `meta` with plain view names.
- **Repeated activation and DETACH.** Remember the successfully activated schema name on the connection. While that schema is attached, every `isa()` call is a no-op, even with a different schema or suffix. After `DETACH`, the next call resolves both arguments afresh. For example, after detaching `meta`, `isa()` activates `information_schema` with plain view names.
- **Automatic activation.** Keep optional activation at connection startup with the same defaults and activation routine. Retain the `SQLITE_OMIT_INFOSCHEMA_AUTOACTIVATE` build flag and the `SQLITE_OMIT_INFOSCHEMA_AUTOACTIVATE` environment variable. Unset, empty and the exact string `0` allow automatic activation at runtime. Every other value suppresses it and leaves `isa()` available.
- **C source organization.** Keep an embedded header section at the top of `src/infoschema.c` for constants, the bulk of the SQL, and prototypes for the standard SQLite module callbacks. Keep the function definitions in the implementation section.
- **Future phase tracking.** Before implementing each eligible SDD phase, reconcile its GitHub labels, milestone, and task issues and verify their associations by readback. The initial phase exercised label and milestone writes with the PAT, issue writes through the connector, and association readback.
- **Test schema.** Use [schema.sql](../ai-logs/test-schema/schema.sql) as the baseline test schema. When designing the first pytest test that uses it, copy the file into `infoschema/tests/` and use that copy in the test. Additional test schemas may be created as needed.

## SQL templates

- Use the view definitions in [info_schema_fixed_sqlite.sql](../ai-logs/reflection/info_schema_fixed_sqlite.sql) as the source for helper queries. Store each complete `SELECT` (including any leading `WITH`) as a const string in the embedded header. Store the public `CREATE VIEW` queries there too. Preserve SQL indentation and line breaks with adjacent C string literals so each query can be read in full.
- For `infoschema_collations`, the complete helper query is `SELECT name FROM pragma_collation_list ORDER BY name;`. The public view template is `CREATE VIEW information_schema.collations__demo AS SELECT * FROM infoschema_collations;`. The suffix affects the view name only.
- Qualify references to other template views with `information_schema` and retain their `__demo` suffix. Keep genuine references to the database being inspected, such as `main.sqlite_schema` and `p.schema = 'main'`. For example, the helper query for `tables_nosqlite` reads:

```c
"SELECT * FROM information_schema.tables__demo AS t \n"
"WHERE t.tbl_name NOT GLOB 'sqlite_*' \n"
"ORDER BY t.type, t.tbl_name; \n"
```

- Render a working copy of the template by replacing each schema and suffix placeholder at its original width. The schema name may be at most as long as `information_schema` (18). The suffix at most as long as `__demo` (6). Pad a shorter schema on the left and a shorter suffix on the right with spaces. A blank suffix therefore contributes six spaces after the view's base name. Padding is SQL whitespace outside the identifier.
- Use unquoted identifiers. After resolving defaults, the schema name must match `[A-Za-z_][A-Za-z0-9_]{0,17}` and the suffix must match `[A-Za-z0-9_]{0,6}` (whole-string matches). A suffix may begin with a digit because it follows the view's base name. Only ASCII characters are accepted, so each occupies one byte in the template.
- When activating a schema, reject any custom schema name that matches a SQLite keyword, regardless of case (for example, `select` or `SeLeCt`). Check the complete, unpadded schema name with `sqlite3_keyword_check()` against the running SQLite build's keyword set. This restriction applies only to the schema argument.

## Initial delivery scope

- The initial campaign covers collations, compile_options, functions, modules, pragmas, databases and main_schema. Campaign 004 covers the remaining reference queries. The approved scope and exact columns are in [PROJECT.md](PROJECT.md).
- Follow V1's DB Browser savepoint fix in the amalgamated core. Commit only the newly attached private database so its views survive rollback of caller edits. Public-API builds require autocommit for fresh activation. Repeated activation while the recorded schema is attached remains a no-op inside transactions.

- Automatic activation reads `SQLITE_INFOSCHEMA_NAME` and `SQLITE_INFOSCHEMA_SUFFIX` independently using the corresponding `isa()` argument rules. Omission bypasses both settings. Explicit activation uses SQL arguments.

## Remaining inventories

- Campaign 004 completes the [reference SQL](../ai-logs/reflection/info_schema_fixed_sqlite.sql). Dependent helpers resolve their companion views using the last successful schema and suffix on that connection. Ordered JSON aggregates require SQLite 3.44 or later with JSON support.

## Autoextension registry

- Generate `SQLITE_AUTOEXT_LIST` as comma-terminated dispatcher entries without brackets. In `infoschema.c`, append the eight guarded built-ins and wrap the combined list in brackets. Include `misc_ext_init.c` ahead of `infoschema.c`.
- When the macro is available, expose `autoexts(name)` as a direct view over `json_each` in name order. Keep runtime loading and callback state outside this list.

## Process environment

- Keep enumeration opt-in under nonzero `SQLITE_ENABLE_ENVIRON`. Share the innocuous registration path with the existing helpers. This grants stored SQL access to host secrets even with schema trust disabled.
- Use a native snapshot per scan. Keep scalar text and render path lists as JSON according to the [approved examples](features/009_3f2b71b-environ/FEATURE.md#value-formatting).

## SQLite binary path

- Use the same nonzero `SQLITE_ENABLE_ENVIRON` switch for `infoschema_sqlite_path()` and the second `stats` measurement. Register the innocuous scalar independently of attachment.
- Identify the engine by the host API table or a bundled static anchor. Keep the loader name as returned, even when relative. No Linux executable fallback. Missing paths yield SQL NULL.
