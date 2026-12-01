# Component design for stored-schema access

## Configuration and cleanup

The module descriptor binds all eleven definitions to `infoschemaConnect`. The constructor initializes `*out` to null, allocates its wrapper, declares the table, and calls `sqlite3_vtab_config(db, SQLITE_VTAB_INNOCUOUS)`. It assigns `*out` only after both SQLite operations succeed. The declaration and configuration share the existing cleanup path. A failure propagates its original code. `xCreate`, `xDestroy` and `xUpdate` stay null. The existing native callback harness can check the option, call count, error code, ownership and successful retry.

## Backing reads

The [architecture review](FEATURE_ARCHITECTURE.md) traces the data and callback names selected by the released queries. The acceptable implementation for every shortcut depends on the compatibility choice below.

| Choice | Consequence for callers | Component and test impact |
| --- | --- | --- |
| Bind internal reads to native metadata | A stored table called `pragma_compile_options` continues to work under its own name. `comps` reports SQLite's actual compile options. | Read fixed PRAGMAs on the invoking handle. Keep catalog reads on `main.sqlite_schema`. Compute projections without invoking substitute application functions. Move the synthetic first-equals cases to the option parser's test boundary. Verify the native inventory in the presence of a benign same-named table. |
| Preserve backing-source substitution | An application can continue to supply a TEMP table of compile options to `comps`. | Identify which indirect reads can honor substitutions and still satisfy SQLite’s innocuousness contract. Document and obtain the maintainer’s decision on any shortcut whose stored-schema coverage must be narrowed. |

Both choices retain normal shadowing of public names such as `funcs`, native data types, connection-specific values and authorization failures. A persistent view and a firing trigger must each be tested after reopening the database, with both trust settings set explicitly. Results must be compared on the handle that actually executes the stored SQL. The existing [native fault tests](../../infoschema/tests/native/faults.c) and [reflection reference queries](spec/shortcuts.md) provide the comparison points.

**Review status.** The constructor and test boundaries are established. The backing-read choice is open. The maintainer already approved the later documentation checkpoints and requested implementation.
