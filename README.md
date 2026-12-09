---
projects:
  - https://chatgpt.com/g/g-p-6a60b416edf081918615b69ac96e4304
  - https://chatgpt.com/g/g-p-6a660e31e55c8191805f7e5893694e70
urls:
---

# SQLite Info Schema

[Project brief](docs/dev/PROJECT.md)

Development uses [SDD Manager](SDD-MANAGER.md). See the [AI-assisted development disclosure](AI_DISCLOSURE.md).

## Query the information schema

After loading the extension, each connection has a private in-memory database named `information_schema`. Query any of its views with ordinary SQL.

```sql
SELECT * FROM information_schema.collations;
SELECT name, narg FROM information_schema.functions WHERE name = 'substr';
SELECT type, name, tbl_name, sql FROM information_schema.main_schema;
SELECT tbl_name, name, hidden FROM information_schema.tables_columns ORDER BY tbl_name, cid;
SELECT src_table, src_cols, candidate_index FROM information_schema.fkey_src_indexes;
```

The [view reference](docs/dev/PROJECT.md) lists the columns, filters and order for all 18 views. The main catalog follows the current transaction. Connection inventories reflect current registrations and attachments.

## Activation and naming

Automatic activation reads `SQLITE_INFOSCHEMA_NAME` and `SQLITE_INFOSCHEMA_SUFFIX` independently from the process environment. An unset or empty name defaults to `information_schema`. An unset or empty suffix defaults to the empty string.

| `SQLITE_INFOSCHEMA_NAME` | `SQLITE_INFOSCHEMA_SUFFIX` | Resulting collations view |
| --- | --- | --- |
| Unset or empty | Unset or empty | `information_schema.collations` |
| `meta` | Unset or empty | `meta.collations` |
| Unset or empty | `_info` | `information_schema.collations_info` |
| `meta` | `_info` | `meta.collations_info` |

The same identifier and length rules as `isa(schema, suffix)` apply. An invalid setting fails automatic activation.

After `DETACH meta;`, calling `SELECT isa();` creates `information_schema` with unsuffixed views (for example, `information_schema.collations`), even if both environment variables are still set. To recreate the custom names explicitly, call `SELECT isa('meta', '_info');` after detaching.

To activate manually from the start, set `SQLITE_OMIT_INFOSCHEMA_AUTOACTIVATE=1` in the process environment before loading the extension or opening a core-enabled connection. An unset variable, an empty string, or the exact string `0` allows automatic activation. Every other value (including `1`, `00`, and `false`) suppresses automatic activation and leaves `SELECT isa();` available. Update scripts that set the former `OMIT_INFOSCHEMA_AUTOACTIVATE` spelling. Defining `SQLITE_OMIT_INFOSCHEMA_AUTOACTIVATE` at build time also suppresses it.

```sql
SELECT isa('meta', '_info');
SELECT * FROM meta.databases_info;
DETACH meta;
SELECT isa();
```

In DB Browser for SQLite with Info Schema bundled into the SQLite amalgamation, run `SELECT isa();` directly in **Execute SQL**. It returns one row containing NULL, which may look blank in the result grid. Run `PRAGMA database_list;` to see the attached schema. In DB Browser 3.13.1 the **Database Structure** tree can still show its previous contents after activation. Switch to **Database Structure** and press **F5** to display the attached schema and its views.

After `DETACH information_schema;`, the same call recreates the default views even inside the editor's savepoint. Reverting pending changes rolls back your edits and leaves those views usable. Builds using only SQLite's public API (including loadable extensions) require autocommit for fresh activation. An existing active schema makes subsequent calls a no-op, including inside a transaction. After detaching it, omitted arguments, NULL and empty strings independently select the defaults `information_schema` and an empty suffix. Custom schema names contain 1–18 ASCII letters, digits or underscores, begin with a letter or underscore, and exclude SQLite keywords. Suffixes allow the same characters in any position, up to six bytes. The fixed helper names (for example `infoschema_collations`) are registered per connection and survive detachment.

## Build and load

Use SQLite 3.44 or later for the headers and runtime. The inventories use virtual tables, the reference PRAGMAs, and JSON aggregates with ordered inputs. The following commands build the single-file extension with headers in the compiler's include path. Supply an include directory with `-I` or `/I` when needed.

Linux:

```sh
cc -std=c11 -O2 -fPIC -shared src/infoschema.c -o infoschema.so
```

Windows from an MSVC developer command prompt:

```bat
cl /nologo /std:c11 /O2 /LD src\infoschema.c /link /OUT:infoschema.dll
```

In the SQLite shell run `.load ./infoschema`. For a custom SQLite core, compile the source with `SQLITE_CORE` and register `sqlite3InfoschemaInit(sqlite3 *)` in the database-open dispatcher. The repository's bundling scripts recognize this entry with `SQLITE_ENABLE_INFOSCHEMA`.

## Run the tests

Run `python -m pytest -q` from the repository root with pytest and an FTS5-enabled SQLite runtime. If Python uses the custom SQLite core with Info Schema built in, leave `INFOSCHEMA_EXTENSION` unset. To test the loadable build with stock SQLite, set `INFOSCHEMA_EXTENSION` to its absolute path. Both modes exercise automatic and manual activation. The catalog tests use [the local schema fixture](infoschema/tests/schema.sql). Release downloads provide `infoschema.c` and its SHA-256 checksum.
