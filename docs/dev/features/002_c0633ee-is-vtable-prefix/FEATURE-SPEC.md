# Prefixed virtual-table names

On each new SQLite connection, Info Schema registers the eleven public module names in the [approved name map](FEATURE.md#prefix-the-info-schema-virtual-table-names). The SQL name for each row is `is_` followed by its v0.5.0 name. This is the entire set of registrations contributed by Info Schema. For example, a client can read the connection’s functions with `SELECT name, narg FROM is_funcs WHERE name = 'abs'`.

## Registration and name resolution

- On two independent, freshly opened connections, the intersection of `pragma_module_list.name` with the old and new names equals the set of eleven prefixed names. Use a build and connections without independently supplied modules under those names. Other SQLite and application modules may appear in the registry.
- Each prefixed name supports direct scans, including the zero-argument table-valued form. A scan on an old name raises a missing-table error when SQLite has no other object or module to resolve. Registration creates zero schema objects and requires no setup SQL from the caller.
- Ordinary name resolution applies to both spellings. For example, an application table named `funcs` retains its rows while `is_funcs` exposes the function inventory. An application table named `is_funcs` can itself take precedence in a query. After the application drops that table, the module is accessible again.
- Each registered table is read-only and eponymous-only. A nonzero argument, `INSERT`, `UPDATE`, `DELETE` or `CREATE VIRTUAL TABLE alias USING is_funcs` against the corresponding module fails. Repeat the checks for every registered name with application data and schema intact.

## Result contract

For every pair in the map, the prefixed table implements the matching [native reference query](../../spec/shortcuts.md). Its public columns, declarations, storage classes, row multiplicities, scan order and rowid behavior follow the [project specification](../../SPEC.md). Predicates, joins, aggregates and caller-specified ordering continue to use SQLite semantics. Each cursor prepares the same backing SQL on the querying handle. Registration, authorization, allocation and scan failures propagate according to the existing contract.

| Reflection scope | Evidence under the prefixed names |
| --- | --- |
| Engine and connection inventories | `is_funcs` reports connection-local registrations and every overload in `builtin, name, narg` order, allowing ties on those keys. `is_colls`, `is_mods` and `is_pragmas` match their native inventories. The module registry includes the prefixed names. `is_comps` splits the raw compile option at its first equals sign using the existing SQL. |
| Database inventory and settings | `is_databases` reports the databases visible to the handle. `is_stats` exposes the same sixteen measurement names, order and value types. Header readings refer to `main`. Counts reflect the current connection and catalog. Compare `is_mods` and the `module_count` row of `is_stats` against native results with the same PRAGMA modules already prepared. |
| Main schema catalog | `is_tables`, `is_views`, `is_indexes` and `is_triggers` inspect `main.sqlite_schema` in the caller’s transaction. The catalog predicates, automatic-index SQL nulls and matching statistics counts follow the native reference, including when a caller reads through a companion view in another schema. |

Native PRAGMA table and column names, SQLite function names, catalog type literals and measurement keys such as `table_count` retain their meaning. A TEMP object substituting for `pragma_compile_options` still supplies the raw strings seen by `is_comps`. A caller’s objects shadowing the listing shortcuts do not change statistics computed from native sources.

## Stored SQL and upgrades

With `trusted_schema` set to either `OFF` or `ON`, a reopened persistent view and a firing persistent trigger can read each prefixed module. A caller can also attach `':memory:'` as `info_schema` and define its own view with an unqualified source such as `FROM is_tables`. The caller chooses the companion view’s name. The extension registers on the supplied connection and leaves attachment, view creation and trust settings to the caller. A backing read denied by the caller’s authorizer also fails through stored SQL.

For the v0.6.0 upgrade, the application updates direct SQL and replaces its stored view and trigger definitions that refer to the old module names. A definition that uses an unresolved old name fails when the view is queried or the trigger executes. When an application object supplies that name, the definition can still execute against that object. The application must identify the intended source before editing its SQL. Opening a database with the new build preserves its stored definitions verbatim. Recreating a caller-owned companion view can keep its public name and change only the source.

## Acceptance

1. On two clean handles, check the exact old/new registry intersection, successful bare and zero-argument scans of every new name, failure of every unresolved old name, and empty application catalogs before fixture creation. Exercise coexistence with an old-name application table and precedence and recovery for a new-name table.
2. Run the existing native-query, cursor, authorization and fault comparisons for the renamed surface. Warm the backing PRAGMAs before observing registry-dependent values. Check function ties by multiplicity and specified keys, preserving the existing affinity and SQL-shadowing cases.
3. Exercise each prefixed table in a persistent view and an executed trigger after reopen, and in a caller-created attached companion view at each trust setting. Compare rows and storage classes to a direct read on that handle, including connection-local functions and main catalog scope.
4. Use a file containing an old-name view and trigger. Open it with the renamed build, verify the stored definitions before use, and observe the failed view read and trigger execution in the absence of an old-name object. Replace their definitions transactionally with the prefixed sources. Reopen, read the view and fire the trigger successfully. A separate application-owned old-name table keeps its name and data.
5. The runnable shell/Python examples, runtime probes and SQL reference headings use the new names. The v0.6.0 release notes list every pair and describe how to migrate direct and stored SQL. The existing build flag, dispatcher entry point and two source release asset names continue to identify the project.
