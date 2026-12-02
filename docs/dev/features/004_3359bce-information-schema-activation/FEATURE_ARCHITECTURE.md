# Architecture for information schema activation

The [existing architecture](../../ARCHITECTURE.md) continues to register and execute the reflection virtual tables. The new activation path adds one scalar function and one connection-owned attachment. All SQL registration stays in `infoschemaInit` in [the extension source](../../../../src/infoschema.c). The catalog virtual table still registers first.

## Entry paths

| Entry | Sequence |
| --- | --- |
| New connection | The generated dispatcher invokes `sqlite3InfoschemaInit` and `infoschemaInit`. After the virtual tables and the DIRECTONLY `isa` function register successfully, the guarded startup block checks the process opt-out. When enabled it calls `infoschemaInitActivate` with defaults. |
| Explicit SQL | The `isa` callback validates positional TEXT inputs and calls the same private routine on `sqlite3_context_db_handle(ctx)`. The callback reports the routine’s result through SQLite’s SQL result API. |
| Companion view | The routine attaches `:memory:` on that handle and installs the requested view over the unqualified eponymous `main_sqlite_schema`. SQLite resolves the registered table when it expands the view, and the existing cursor reads the same handle’s main catalog. |

The opt-out compiler definition excludes only the open-time block and its environment read. Runtime opt-out checks the process environment at each open. On Linux read the process variable directly. On Windows use the wide Win32 process-environment API so a host can also change the setting between opens. Both paths treat an unset or empty value as enabled. Manual activation uses the initial defaults after an opted-out open.

## State and failure boundaries

The SQLite handle owns the saved alias, prefix, and attachment ownership evidence through extension-specific connection client data. SQL executed for activation runs on that same handle and follows the handle’s transaction and authorization rules. A fresh handle gets its own state and in-memory database. Closing it releases both.

Check the saved alias in `pragma_database_list` and confirm ownership before any detach. An application can remove or replace an attachment via SQLite, so saved configuration and a matching alias alone are insufficient. The [approved brief](FEATURE.md) distinguishes a missing attachment from a collision and requires lifecycle errors to surface through SQLite. The companion view provides the initial ownership evidence in the component design.

The dispatcher’s existing status path stays intact. The scalar callback can also propagate a textual diagnostic. For startup, prepare all needed SQL and check its return status inside the open-time path. Verification must observe that an injected error reaches the caller of the project’s actual amalgamated dispatcher. A probe against SQLite 3.46.1 showed that SQLite can attach an in-memory database and create a view from an automatic-extension callback. The custom dispatcher and error path require product tests.
