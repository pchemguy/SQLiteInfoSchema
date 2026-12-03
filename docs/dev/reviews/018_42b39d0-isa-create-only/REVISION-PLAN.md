# Revision plan for create-only InfoSchema activation

Campaign `018_42b39d0` starts at `42b39d0aac03c063a13b7020e79786131da7c6b8`. The creation parent and integration target are `main`. The working branch is `revision/018_42b39d0-isa-create-only`.

The user requested that `isa()` create the companion only when the calling connection has no active InfoSchema attachment. The current [activation contract](../../SPEC.md#information-schema-activation) compares aliases and prefixes, can replace its attachment, and reserves the text `'NULL'` to detach and reset. DB Browser for SQLite's Execute SQL worker opens a savepoint while fetching SELECT results, which triggers the autocommit requirement for replacing an owned attachment.

## Intended SQL behavior

- On a connection with an active InfoSchema companion, every valid call to `isa` returns `0` and leaves the existing alias and views in place. Requested aliases and prefixes are used only for creation. In particular, a valid requested alias already occupied by a different database still has no effect while the companion is active.
- Validate supplied arguments even when a companion is active. Reject SQLite keywords in the first argument, regardless of case, including `'NULL'` and `'is'`. SQL NULL remains invalid as an argument. The prefix follows its existing rules.
- When the companion is absent, create it using the requested alias and prefix or the standard defaults for omitted or empty arguments. Reject an occupied alias without altering that database. After an explicit SQLite `DETACH DATABASE`, a subsequent call can create a companion again using these same rules.
- Preserve automatic activation, its opt-outs, and first-time creation inside a transaction or savepoint. Applications that want custom names at startup can disable automatic activation and make their desired call first.

## Ordered revisions

| Action | Change | Acceptance |
| --- | --- | --- |
| V-001 | Update the [SQL contract](../../SPEC.md#information-schema-activation) and current user and developer documentation for create-only activation. | Examples cover default activation, selecting a custom alias and prefix on first use, and explicitly detaching with SQLite SQL. Current instructions reflect that a second valid call has no effect. |
| V-002 | Simplify activation and connection state in [infoschema.c](../../../../src/infoschema.c). Update the activation pytest coverage. | Changed arguments leave the active companion intact in autocommit and under a savepoint. Keywords fail both with and without an active companion. Cover custom first activation, manual detach and recreation, alias collisions, first-time savepoint activation and rollback, and both automatic activation build variants. |
| V-003 | Verify the revised client behavior and record the results. | Run the full pytest suite for both build variants. In DB Browser's Execute SQL path with a writable database, verify that a valid call with changed arguments returns `0` while the original companion stays available, and that a first custom activation works with startup activation disabled. |

This checkpoint opens the campaign for review. Source changes and test execution belong to the subsequent revision work.
