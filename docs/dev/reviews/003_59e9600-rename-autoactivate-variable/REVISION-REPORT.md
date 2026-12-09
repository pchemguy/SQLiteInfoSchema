# Runtime autoactivation switch verification

A-001 completed. Windows and POSIX now read SQLITE_OMIT_INFOSCHEMA_AUTOACTIVATE. The README, specification, decisions and pytest fixtures use the new spelling. A regression test keeps the retired spelling from silently becoming an alias.

- The new regression failed against the previous loadable extension. All 34 tests passed against the revised loadable extension and all 34 passed against the amalgamated core on Linux with SQLite 3.50.4.
- With the retired variable set to 1, an unset or empty new variable allowed automatic activation. Values 0, 1 and disabled suppressed it. Manual activation produced seven views in every case. A separate compile-time omission build suppressed automatic activation in every case.
- With only the retired variable set, DB Browser for SQLite 3.13.1 created an in-memory table and returned (42, 'q') from its catalog join. Following detach and manual activation, Revert Changes removed the pending edit, PRAGMA database_list showed information_schema, and F5 on Database Structure displayed seven views.
- SQLiteStudio (Letos) 4.0.4 created a writable table with the same environment. Reopening its database independently confirmed the persisted join result (42, 'q').
- Desktop checks ran on Linux. Native Windows compilation and execution were unavailable.
