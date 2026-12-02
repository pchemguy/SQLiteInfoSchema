# Activate the information schema

The custom SQLite build exposes `isa`, a connection-local activation function registered with `SQLITE_DIRECTONLY`. It attaches a private in-memory database to the calling handle and installs the first companion view over `main_sqlite_schema`. An application can query the view from the same connection.

```sql
SELECT isa();
SELECT * FROM information_schema.main_schema;
```

A caller can supply a schema name and a verbatim view-name prefix. These examples show separate activation choices, followed by reset.

```sql
SELECT isa('metadata', 'app_');
SELECT * FROM metadata.app_main_schema;
SELECT isa('NULL');
```

SQLite passes function arguments by position. The proposed public forms are `isa()`, `isa(name)`, and `isa(name, prefix)`. In prepared SQL, `isa(:information_schema_name, :information_schema_prefix)` uses named bind parameters. The `name=value` expressions from the request evaluate SQL equality before calling the function.

## Configuration and lifecycle

Both supplied values must be SQL TEXT. An empty string is permitted. Nonempty values must follow SQLite’s unquoted identifier rules, with prefix validation applied to the identifier fragment and the generated view name. The schema name may be the case-insensitive text `'NULL'` as a reset command. Other SQLite keywords are rejected as schema names. Reset detaches the extension’s information schema and clears its saved configuration to the defaults. SQL `NULL` is a different value and fails the text requirement.

An omitted or empty argument keeps its saved value. A valid argument with `len > 0` supplies the new value, including a one-character schema name or prefix. The text `'NULL'` in the schema-name position performs the reset described above. The initial and reset defaults are schema `information_schema` and an empty prefix. An effective change to either setting recreates the attachment; a call with both settings unchanged leaves an existing attachment in place. If the saved attachment is missing, a regular call recreates it with the effective settings. Reset still clears the saved configuration when the attachment is absent. Schema aliases follow SQLite’s case-insensitive identifier matching. A prefix is concatenated exactly as supplied, including any separator the caller wants.

Saved values and attachment ownership belong to the invoking connection. Activation checks the saved alias against `pragma_database_list`; the name alone does not establish ownership. If an application attachment occupies the desired name, SQLite reports a conflict and the application’s attachment remains open. Validate new arguments before detaching anything. If SQLite refuses a detach or attach, preserve its result code and diagnostic, and keep the saved state consistent with the attachment that remains.

## C entry and automatic activation

Define `infoschemaInitActivate` before `infoschemaInit`. The C routine returns a SQLite result code and supplies an error message through a SQLite-style output parameter on failure. The proposed SQL result is integer `SQLITE_OK` (0) for success, a no-op, or reset. Failures surface as SQLite statement errors carrying the relevant code and message.

`infoschemaInit` registers the reflection modules and `isa` first. The default build then runs `infoschemaInitActivate` with schema `information_schema` and an empty prefix. A failed automatic activation follows the existing initialization error path. Successful activation uses one attachment slot on the connection.

| Control | Effect |
| --- | --- |
| Compile definition `SQLITE_OMIT_INFOSCHEMA_AUTOACTIVATE` | If defined, compiles out the automatic activation block in `infoschemaInit`, including the environment check. |
| Process environment variable `OMIT_INFOSCHEMA_AUTOACTIVATE` | If the automatic block is present, `infoschemaInit` reads the current process environment for each new connection. A nonempty value skips automatic activation. An unset or empty value allows it. |

Set the environment variable before opening a connection, either in the launching shell or in the application process. A change applies to subsequent opens. Existing connections retain their current attachment state. Both opt-outs apply to automatic activation only. Explicit `SELECT isa();` works with either opt-out.

The first view has the name `<prefix>main_schema` inside the chosen attachment. Its definition selects all five columns from the unqualified `main_sqlite_schema` virtual table. This gives the attached view the main catalog’s original rowids and filtering. The feature adds one view. Applications can still create their own companion views and use the registered reflection tables directly.

## Acceptance

- Exercise default activation, a custom name and prefix, independent blank or unchanged values, one-character inputs (for example, `isa('x', 'p')` creates `x.pmain_schema`), repeated calls, a missing saved attachment, and the text reset command on two independent handles.
- Check wrong types, malformed identifiers, embedded NUL, reserved names, an application-owned alias, and SQLite failures during attachment and detachment. Confirm the result code, text diagnostic and recoverable state.
- Read the companion view with both trust settings. Verify that `isa` is rejected when a stored view or trigger tries to invoke it.
- Verify that the default build creates `information_schema.main_schema` on a fresh connection with the environment variable unset or empty. With a nonempty value, verify that opening a connection skips automatic attachment and an explicit `isa()` still works. Change the process setting between two opens and check both handles.
- Build with `SQLITE_OMIT_INFOSCHEMA_AUTOACTIVATE` defined. Check that opening a connection skips automatic attachment regardless of the environment and that explicit `isa()` can still create the view.
