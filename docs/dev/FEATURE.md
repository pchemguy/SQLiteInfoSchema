# Live system-object visibility and stats schema selection

Applications can change whether Info Schema shows SQLite-managed tables and indexes on a running connection. The third positional argument to `isa(name, prefix, hide_system)` accepts integer `0` or `1`. Omission and autoactivation use `0` and include `sqlite_*` objects. Setting `1` excludes names matching `GLOB 'sqlite_*'` from the companion's `"~tables"` and `"~indexes"` helpers and the views backed by them. Changing the setting on an active companion keeps its attachment alias and public view prefix. The next queries observe the new setting without detaching.

Applications can explicitly select the target schema for the public `stats` view through SQL and change it on the active companion. The view defaults to `main` until a target is selected. Subsequent reads use the selected schema for header values, journal mode, and catalog counts. This selection is local to the connection. Direct calls such as `"~stats"('aux')` continue to use their explicit schema argument. Connection-wide measurements still describe the calling connection.

Companion statistics derive catalog counts from the actual helper result sets. They use SQL `count(*)` over `"~tables"`, `"~views"`, `"~indexes"`, and `"~triggers"` for the same effective schema, composing the resulting rows with the other measurements via `UNION ALL`. Counts follow live catalog changes and visibility updates. Stats retain their existing keys, order, and storage classes.

The setting is connection-local and scoped to the companion's table and index listings. The complete catalog remains available through `pragma_schema` and `"~catalog"`. Named providers created independently of `isa()` retain their existing behavior and continue to work without a companion. The views and helper calls continue to support both `trusted_schema` settings.

This changes the default results of companion table and index listings and their corresponding totals. Consumers that want the previous filtered results can call `SELECT isa('', '', 1);`.
