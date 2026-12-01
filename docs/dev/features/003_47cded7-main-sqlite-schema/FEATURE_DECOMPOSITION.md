# Component design for `main_sqlite_schema`

The [approved query](FEATURE.md) fits the existing [definition and cursor model](../../DECOMPOSITION.md). The work is confined to a definition, its registration position, and the consumers that describe or test it.

## Definition and registration

Insert one entry at the beginning of `infoschemaDefs` in [the extension source](../../../../src/infoschema.c). Its `zName` is `main_sqlite_schema`. Its `zDecl` is `CREATE TABLE x(rowid INTEGER, type TEXT, name TEXT, tbl_name TEXT, sql TEXT)`. Its `zSql` is the approved query against `main.sqlite_schema`. Each declared column corresponds to the backing result at the same ordinal. The four type-specific catalog definitions continue to own their selection rules. In particular `is_indexes` includes the internal index created for a UNIQUE constraint.

The current loop passes entries to `sqlite3_create_module` in array order. It already returns the original error at the first failed call. The shared constructor declares the table and applies `SQLITE_VTAB_INNOCUOUS`; the cursor prepares the query on the handle that invoked the scan. Reading through a caller-created companion view therefore uses the reader’s own main catalog and transaction.

## Two meanings of row identity

The new table exposes an ordinary visible column named `rowid`. For `SELECT *`, `v.rowid`, a predicate on `rowid`, or an outer sort on that name, SQLite reads the value forwarded by `xColumn` from backing result column zero. Declare it as `INTEGER` with no primary-key constraint. The [cursor’s existing `xRowid`](../../../../src/infoschema.c) continues to supply its internal one-based scan position. A catalog entry can sort first while having rowid 6. The public contract specifies the five named columns.

Two observations on the released custom SQLite 3.55.0 support this choice. A temporary view over the exact native query reports the five declared types above. In SQLite’s built-in `rtree_i32(id, rowid, upper_bound)`, the row `(91,4,8)` returns `(4,91)` for `SELECT rowid, _rowid_` and matches `WHERE rowid=4`. This distinguishes a declared virtual-table column from the callback row identifier without adding a production callback.

## Test boundaries

| Owner | Required adaptation |
| --- | --- |
| [Native cursor fixture](../../../../infoschema/tests/native/cursor.c) and [fault fixture](../../../../infoschema/tests/native/faults.c) | Both currently use definition slot zero as a populated function listing. Select the `is_funcs` fixture by name so restart, second-step faults, cleanup and retry continue exercising the same data. The private `probe_funcs` registration remains usable with an empty main catalog. |
| [Registration interceptor](../../../../infoschema/tests/native/faults.c) | Observe attempted names in call order independently of the definition array. Verify the first attempt and the existing names that follow it. Inject the first-call failure, check the attempted-name sequence and original dispatcher result, and retain the existing later-failure and clean retry checks. The module inventory is an availability check. |
| [Native query reference](../../spec/shortcuts.md) and [comparison code](../../../../infoschema/tests/contracts.py) | The release adds an exact `## main_sqlite_schema` entry for the approved projection. The existing per-name reader pairs it with the module on the same connection. It compares all five columns in order. |
| [SQL surface tests](../../../../infoschema/tests/test_surface.py) and [catalog fixture](../../../../infoschema/tests/catalog.sql) | Include the mixed catalog in the complete module set, shell comparisons, and stored-SQL and read-only parametrization. The four existing type-specific counts continue to use their own list. Keep the fixture’s same-named objects in three schemas, internal index, and explicit main index. |

The extension registers reflection modules. The caller owns attachment, companion views, and the trust policy for stored SQL.
