# Activation components and ownership

The [activation architecture](FEATURE_ARCHITECTURE.md) adds a private routine in `src/infoschema.c` before `infoschemaInit`. The current [decomposition](../../DECOMPOSITION.md) continues to govern the registered virtual tables and their cursors.

| Component | Responsibility |
| --- | --- |
| `infoschemaInit` | Register the existing virtual tables in order and the three fixed arities of `isa` with `SQLITE_UTF8` and `SQLITE_DIRECTONLY`. Once registration succeeds, run the guarded default activation. |
| SQL callback | Validate supplied arguments using their SQLite storage class and byte length. Provide omitted arguments as empty input to the shared resolver. Obtain the handle from the SQL context, pass it to the activator, and report a SQLite integer result or error. |
| `infoschemaInitActivate` | Take the handle, name and prefix inputs, and a SQLite-style error output. Resolve default, retained, replacement and reset settings and execute SQL on that handle. Return a SQLite code and, when available, a message allocated by SQLite. Callers free it with `sqlite3_free`. |
| Connection client data | Own the last successfully chosen alias and prefix, plus the identity of the installed attachment. Use an Info Schema-specific key with `sqlite3_get_clientdata` and `sqlite3_set_clientdata`. Register the destructor once and release owned strings with SQLite’s allocator. Initial state represents the defaults with no confirmed attachment. |
| Owned companion view | Store a fresh random token in an SQL comment immediately before the view’s SELECT. Check the expected schema, view name, and stored definition and token before detaching an attachment from a previous call. The token associates the view with the handle’s state without adding a marker table. |

Use SQLite’s identifier rules, its keyword table for the schema alias, and SQLite’s identifier escaping when constructing SQL. Validate complete inputs, including embedded NUL, before executing SQL. Finalize ownership queries before `DETACH`. Allocate prospective saved values before changing the attachment. Mark the new attachment installed and commit both values after the view is created.

For a matching alias without the ownership token, preserve the attachment as application-managed. If the application changes or removes the owned view, the extension can no longer identify that attachment for automatic detach. A token is an ownership convention for ordinary SQLite operations and can be copied by a caller that can already manage its own attachments.

Plan replacement and reset so validation, alias collision, or an active transaction is detected before mutation. If detaching the owner fails, keep its settings and ownership. If installation fails after a successful detach, retain the previous settings for retry and clear their active ownership. Attempt to detach any new attachment after failed view creation. If cleanup also fails, surface the original SQLite failure and report the remaining attachment. Probe results on SQLite 3.46.1 show that the view comment survives in `sqlite_schema.sql`, an independent replacement view lacks the token, and rollback can remove a view while keeping its newly attached database.

[SQLite connection client data](https://www.sqlite.org/c3ref/get_clientdata.html) · [SQLite function results](https://www.sqlite.org/c3ref/result_blob.html)
