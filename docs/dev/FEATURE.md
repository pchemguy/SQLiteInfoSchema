# Activate the information schema on demand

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

The proposed interpretation of the length and blank rules is that an omitted or empty argument keeps its saved value. A valid one-character argument selects that setting’s default. A longer argument supplies the new value. The initial and reset defaults are schema `information_schema` and an empty prefix. An effective change to either setting recreates the attachment; a call with both settings unchanged leaves an existing attachment in place. If the saved attachment is missing, a regular call recreates it with the effective settings. Reset still clears the saved configuration when the attachment is absent. Schema aliases follow SQLite’s case-insensitive identifier matching. A prefix is concatenated exactly as supplied, including any separator the caller wants.

Saved values and attachment ownership belong to the invoking connection. Activation checks the saved alias against `pragma_database_list`; the name alone does not establish ownership. If an application attachment occupies the desired name, SQLite reports a conflict and the application’s attachment remains open. Validate new arguments before detaching anything. If SQLite refuses a detach or attach, preserve its result code and diagnostic, and keep the saved state consistent with the attachment that remains.

## C entry and optional automatic activation

Define `infoschemaInitActivate` before `infoschemaInit`. The C routine returns a SQLite result code and supplies an error message through a SQLite-style output parameter on failure. The proposed SQL result is integer `SQLITE_OK` (0) for success, a no-op, or reset. Failures surface as SQLite statement errors carrying the relevant code and message.

`infoschemaInit` registers the existing reflection modules and `isa`. An opt-in compiler definition, `SQLITE_ENABLE_INFOSCHEMA_AUTOACTIVATE`, calls the same routine from `infoschemaInit` with the defaults after the required registrations are available. The define is off by default. A failed automatic activation follows the project’s existing initialization error path.

The first view has the name `<prefix>main_schema` inside the chosen attachment. Its definition selects all five columns from the unqualified `main_sqlite_schema` virtual table. This gives the attached view the main catalog’s original rowids and filtering. The feature adds one view. Applications can still create their own companion views and use the registered reflection tables directly.

## Acceptance

- Exercise default activation, a custom name and prefix, independent blank or unchanged values, one-character inputs, repeated calls, a missing saved attachment, and the text reset command on two independent handles.
- Check wrong types, malformed identifiers, embedded NUL, reserved names, an application-owned alias, and SQLite failures during attachment and detachment. Confirm the result code, text diagnostic and recoverable state.
- Read the companion view with both trust settings. Verify that `isa` is rejected when a stored view or trigger tries to invoke it.
- Run a build with the compile definition and a build with the default settings. Verify the initial attachment state and view content on fresh connections.
