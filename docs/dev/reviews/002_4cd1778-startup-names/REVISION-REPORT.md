# Startup naming verification

A-001 completed on revision/002_4cd1778-startup-names. Automatic activation reads both process settings before attaching a database. SQL calls and startup share identifier validation. Failure cleanup uses the actual attached name. The README, specification and exploratory notes record the startup contract.

- Against baseline 4cd1778, ten of the eleven new cases failed. The both-empty case already matched the defaults.
- On Linux with SQLite 3.50.4, all 33 pytest cases passed against the loadable extension and all 33 passed against the amalgamated core. Coverage includes each variable alone, both together, empty and maximum-width inputs, invalid values, suppression, retry and manual defaults after detach.
- A separate build with SQLITE_OMIT_INFOSCHEMA_AUTOACTIVATE ignored invalid startup settings and created seven default views on explicit activation.
- In DB Browser for SQLite 3.13.1 with the two settings set to meta and _info, New In-Memory Database created q and the catalog join returned (42, 'q'). After DETACH meta, Execute SQL ran SELECT isa(). Revert Changes removed a pending insert and preserved the original row and seven default views.
- In SQLiteStudio (Letos) 4.0.4 with the same settings, the editor created q, inserted 42 and queried meta.main_schema_info. Reopening its database independently confirmed the persisted query result (42, 'q').
- Native Windows compilation and GUI execution were unavailable on the Linux host.
