# Information schema activation specification

The [approved feature brief](FEATURE.md), [activation architecture](FEATURE_ARCHITECTURE.md), and [component design](FEATURE_DECOMPOSITION.md) define the delta to the [released SQL contract](../../SPEC.md). Each connection can activate a private in-memory schema with one companion view.

## SQL arguments and results

| Call | Inputs |
| --- | --- |
| `isa()` | Resolve both settings from the saved values. A fresh or reset connection starts with `information_schema` and an empty prefix. |
| `isa(name)` | Supply the name and retain the saved prefix. |
| `isa(name, prefix)` | Resolve each position independently. An empty string keeps the saved value for its position. |

Register precisely those arities as `SQLITE_DIRECTONLY`. Top-level SQL may call the function at either `trusted_schema` setting. SQLite rejects stored views and triggers that try to invoke it. Supplied arguments must have TEXT storage class. Validate all supplied values before mutation, including the prefix when resetting. Reject embedded NUL or an identifier with illegal characters. For a nonempty value, apply the grammar of an unquoted SQLite identifier to the name or prefix fragment, then validate the completed view identifier. Use the SQLite keyword table to reject a reserved schema name, except case-insensitive text `'NULL'`. The final identifier is the exact prefix concatenated with `main_schema`. SQLite performs ordinary name matching for the generated object.

On success, no-op or reset, return SQL integer `0` (`SQLITE_OK`). Invalid arguments report `SQLITE_ERROR` with a diagnostic identifying the invalid input or expected class. The activator returns native SQLite codes for allocation and SQL execution failures and supplies an allocated diagnostic when available. The scalar callback sets SQLite’s error text and result code so the caller sees a statement failure. Use the SQLite allocator and the out-of-memory result API as appropriate.

## Lifecycle

Compare schema aliases using SQLite’s identifier matching. Compare the prefix as text. Use `pragma_database_list` to locate the saved alias and the owned view definition to confirm its identity. Validate the desired name and an existing target collision before detaching an owned schema.

| Starting state and request | Result |
| --- | --- |
| Confirmed owned attachment and both effective settings match | Return success without replacing the attachment. Existing contents and cursors stay usable. |
| Desired alias is free and the saved attachment is missing | Attach `:memory:` at the effective alias and create the marked view. Save the effective settings after success. |
| Confirmed owned attachment and either effective setting changes | Detach the owned schema, attach at the effective alias and create the marked view. The new attachment has a fresh identity. |
| Desired alias is occupied by a different attachment | Return an error and preserve existing attachments and saved settings. This includes an application replacement that uses the saved alias. |
| Text `'NULL'`, any combination of case | Detach the confirmed owned schema if present, restore the defaults and return success. If an application attachment now occupies the saved alias, leave it in place and restore the defaults. |

Creating, replacing or detaching an owned attachment requires autocommit. A call requesting a change while a transaction is active reports `SQLITE_ERROR` before changing the attachment or the saved values. A no-op or reset with no owned attachment can finish inside a transaction. SQLite can also refuse an attachment operation for another reason, including a busy schema, the attachment limit, authorization or allocation. A failed detach leaves the last known state in place. If attachment or view creation fails after the old schema has been detached, keep the old settings available for retry without marking an attachment active. Attempt to clean up the new attachment after failed view creation. If cleanup also fails, preserve the original error code, identify the cleanup failure in the text, and leave the attachment unclaimed. The same code path never detaches a foreign attachment based on the name alone.

Read the view in the form `SELECT * FROM information_schema.main_schema` with the defaults. Its defining query is `SELECT * FROM main_sqlite_schema`. Compare its five columns and contents with the direct virtual table on the same connection. It exposes the same native catalog rowids and main transaction changes. Existing reflection modules keep their registration names, order and SQL contracts. On the default build `is_databases`, `is_stats` and `is_funcs` report the corresponding live attachment or function registration through their existing queries.

## Connection initialization

| Build and current process environment | State after a successful fresh open |
| --- | --- |
| Default build, runtime variable unset or empty | Automatically created `information_schema.main_schema`. |
| Default build, `OMIT_INFOSCHEMA_AUTOACTIVATE` nonempty | No automatic attachment. An explicit `isa()` can activate the defaults. |
| Build defines `SQLITE_OMIT_INFOSCHEMA_AUTOACTIVATE` | Automatic block and environment read are excluded. Explicit `isa()` remains available for every environment value. |

The guarded activation runs after successful module and function registration. A failed automatic activation propagates its SQLite result through the existing initializer and dispatcher. Test the actual amalgamated build’s open result and cleanup. Read the environment on each open, including a process update made after a prior connection opens. That update only affects future opens.

## Acceptance

- Verify arities, function flags, return values, invalid arguments and DIRECTONLY enforcement. Compare the new view with the native catalog projection at both trust settings, including an empty catalog, stored objects and rollback of ordinary main-schema DDL.
- Exercise independent handles, blank inputs, repeat calls, alias and prefix changes, text reset, manually detached state, collisions and an external replacement at the saved alias. Verify no-op identity by storing a marker row in the owned attachment and reading it after a repeated call.
- Verify denial and original error reporting for ATTACH, CREATE VIEW and DETACH. Check cleanup, retained values, transaction rejection before mutation, and retry after clearing the blocker. Verify that partially installed state does not become an owned replacement.
- Exercise the initialization matrix and an open-time failure in a custom build. Compare default, runtime-opted-out and compile-omitted results from fresh Python or shell connections. Run the existing suite against the rebuilt artifacts.
