# Trust boundary for Info Schema scans

The eleven public names use one module and one constructor. A successful `infoschemaConnect` declares the columns and applies `SQLITE_VTAB_INNOCUOUS` before publishing its table wrapper. A failed operation frees the wrapper and returns the original SQLite result. The application owns the database handle and chooses its trust setting. Registration, read-only operation and the eponymous-only module interface follow the [main architecture](../../ARCHITECTURE.md).

## Review of the released implementation

| Public shortcuts | Data and dependency on the caller |
| --- | --- |
| `databases`, `funcs`, `colls`, `mods`, `pragmas` | Read connection-specific paths and registries through named table-valued PRAGMAs. Reporting a registered function, module or collation requires its metadata. Its user callback is independent of that metadata. |
| `comps` | Reads compile options through a named source, then calls `instr` and `substr` to split each option. An existing regression deliberately supplies a TEMP table with the backing name. |
| `tables`, `views`, `indexes`, `triggers` | Read names and stored DDL from the qualified `main.sqlite_schema`. The table listing additionally uses the SQL `GLOB` operator, whose implementation can be replaced by an application. |
| `stats` | Reads header fields, connection inventories and catalog counts. Its current SQL also resolves functions such as `sqlite_version`, `sqlite_source_id` and `count` on the calling connection. |

An outer view or trigger is authorized to see the documented metadata once the public table is declared innocuous. The backing query is separately prepared inside `xFilter`. Selecting metadata must respect the connection's authorizer and the trust rules for application code. The name of a stored table or view that shadows a **public** shortcut continues to resolve normally. Substituting a **backing** source for a native metadata source is a distinct behavior. [Reviewed source](https://github.com/pchemguy/SQLiteInfoSchema/blob/335f2a93aba9a309a2acec4763b18ae8ea272d7e/src/infoschema.c) · [Existing substitution test](https://github.com/pchemguy/SQLiteInfoSchema/blob/335f2a93aba9a309a2acec4763b18ae8ea272d7e/infoschema/tests/test_inventories.py)

## SQLite verification

On SQLite 3.54.1, a fresh in-memory connection successfully prepared both `SELECT name FROM pragma_function_list` and `PRAGMA function_list` with `sqlite3_prepare_v3` and `SQLITE_PREPARE_FROM_DDL` when `trusted_schema=ON`. With it explicitly set to `OFF`, the SELECT returned `SQLITE_ERROR` with `unsafe use of virtual table "pragma_function_list"`; the literal PRAGMA prepared successfully. Applying that prepare flag wholesale to the existing SELECTs therefore fails the required stored-view case. [SQLite prepare flags](https://sqlite.org/c3ref/c_prepare_dont_log.html) · [SQLite virtual-table options](https://sqlite.org/c3ref/c_vtab_constraint_support.html)

## Scan ownership

Every scan uses the invoking connection, its transaction, attachments, registries and authorizer. A cursor owns its resources, including any statement needed to collect metadata. Results and state are private to each scan. Public names, declared columns, SQLite storage classes, scan order and failure cleanup are the compatibility checks for either internal design. The definition of each backing source belongs to component design.

## Component decision

The maintainer selected SQL for the compile-option projection and intends to reuse the expressions in custom `info_schema` views. The maintainer clarified that the current extension opens no schemas. The later in-memory attachment will expose the same reflection tables through companion views. The [component design](FEATURE_DECOMPOSITION.md) distinguishes the stored-view permission from how backing object and function names resolve.

## Released baseline on the custom build

The GCC and Conda harness built SQLite 3.55.0 from source ID `2026-12-01 12:28:04 11e29bab479771685ef816043c124ab1115711d1a8e9c529a7b48ee241912517` with Info Schema enabled. All 50 existing tests passed from both supported pytest directories. A separate file-database check created a persistent view and trigger per shortcut, closed the database, and reopened it. With `trusted_schema=OFF`, all eleven view reads and eleven trigger firings reported unsafe virtual-table use. With `trusted_schema=ON`, all 22 operations succeeded. This establishes the pre-change result for the acceptance tests. [GCC harness](https://github.com/pchemguy/SQLite-ICU-MinGW/tree/9bf8ac241538c7aee51f60f04c4a528c8cf2f743/Current/GCC)

## Attached `info_schema` consumer

The following three views were exercised in a manually attached in-memory `info_schema` on the released extension with custom SQLite 3.55.0. The sample input for the projection was `OPT=a=b`.

| View's SELECT | `trusted_schema=ON` | `trusted_schema=OFF` on v0.4.1 |
| --- | --- | --- |
| `SELECT name, value FROM comps` | 70 build options | SQLite rejected `comps` |
| `SELECT compile_options FROM pragma_compile_options` | 70 build options | SQLite rejected `pragma_compile_options` |
| Split the supplied text with the built-in `instr` and `substr` | `('OPT', 'a=b')` | `('OPT', 'a=b')` |

The requested configuration applies to the first view's source. A future view that reads a raw table-valued PRAGMA refers to a different virtual table. The test isolates that choice of source from the SQL projection. The option count describes this build.
