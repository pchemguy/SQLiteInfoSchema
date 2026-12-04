# Architecture

The companion views in [PROJECT.md](PROJECT.md) read local instances of one read-only SQLite virtual table module. SQLite owns the schema, connection registries, and build information that the module exposes.

## Registration on a new connection

The custom build includes `infoschema.c` in the amalgamation and enables `SQLITE_ENABLE_INFOSCHEMA`. SQLite's `SQLITE_EXTRA_AUTOEXT` hook invokes the generated `sqlite3ExtraAutoExtInit(db)` dispatcher. Its entry calls `sqlite3InfoschemaInit(db)`, which delegates to `infoschemaInit(db)`. The integration points are in the [build harness](../../sqlite_msbuild.bat), [dispatcher generator](../../tool/patch_sqlite_misc_autoext.tcl), and [extension source](../../src/infoschema.c).

The initializer registers `pragma_schema` for eponymous catalog queries and named instances, then registers the three DIRECTONLY arities of `isa`. Registration errors propagate through the dispatcher. The guarded startup block calls `infoschemaInitActivate` after registration. The block checks the process environment on each open and is compiled out with `SQLITE_OMIT_INFOSCHEMA_AUTOACTIVATE`.

The module supplies a shared creation and connection callback and leaves `xUpdate` unset. Its constructor declares the selected source's columns and calls `sqlite3_vtab_config(db, SQLITE_VTAB_INNOCUOUS)` before publishing the wrapper. Persistent views and triggers can read eponymous catalog queries or named instances in their own schema under either trust setting. Reads execute on the calling connection and follow its authorizer. See SQLite's [virtual table mechanism](https://sqlite.org/vtab.html).

## Activation ownership

Manual SQL and automatic startup call the same activator. Connection client data holds the attachment alias and ownership-marked catalog view definition. The activator reads native `PRAGMA database_list` and checks the stored view SQL. A valid call returns immediately when the owned attachment exists. Otherwise, activation creates the companion at a free alias, builds the named virtual tables, and then builds the views with the supplied prefix. The ownership-marked catalog view selects from local `_catalog`. Detaching removes the companion and a subsequent call can create it at a different alias or with a different prefix.

## Query execution and ownership

| Lifetime | Data and responsibility |
| --- | --- |
| Custom SQLite library | Immutable definitions hold column declarations and backing SQL or native PRAGMA statements. |
| Virtual table on a connection | The table retains its SQLite handle and definition. A catalog or statistics instance holds its creation default for the hidden schema argument. |
| Open cursor | Each scan owns its statement and position. A self-join or interleaved statement creates independent scans. |

Catalog scans resolve the effective schema per cursor and quote its identifier before reading `sqlite_schema`. The full catalog exposes the source rowid as its first column. Inventory instances read native PRAGMAs on the active connection. The compile options column callback splits the raw option at its first equals sign. Statistics bind header values and live connection-wide inventory counts and use a schema-specific query for the object counts. The module count includes every native registry row.

The planner binds a usable equality constraint on the hidden schema column where applicable. SQLite handles the remaining predicates and caller ordering. The companion views arrange rows using the order in the [SQL reference](spec/shortcuts.md). Rescans finalize the previous statement before preparing the next one. Prepare and step errors propagate to the caller, and closing a cursor releases its statement.

## Verification

Fresh connections exercise registration and optional automatic activation. Comparisons with native PRAGMAs and catalog queries use the same connection and registration state. Stored views and triggers exercise named instances with both trust settings. Native C probes verify restart, multiple cursors, and error propagation.
