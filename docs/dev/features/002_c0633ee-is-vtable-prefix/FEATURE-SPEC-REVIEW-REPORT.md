# Review of the prefixed-name specification

## Current gate

**Ready for delivery planning.** Reviewed [FEATURE-SPEC.md](FEATURE-SPEC.md), Git blob `087b2fc0bbf0dadc25d99f9e52e777c7a677db8e`, against the [approved feature brief](FEATURE.md), blob `c4a706678266f440f0099e411f6ea5c142ea0e0a`. The [v0.5.0 baseline](https://github.com/pchemguy/SQLiteInfoSchema/tree/c0633ee54be6dfe1e7525cbe272628e3d20b2fc2) supplies the [SQL specification](../../SPEC.md) (`40153719d8ba8a227cdc9e2e39cf5e96b2dac021`), [reference queries](../../spec/shortcuts.md) (`83e857e632a82f9fcf12b15591ec9df563cbeb95`), [architecture](../../ARCHITECTURE.md) and [component decomposition](../../DECOMPOSITION.md). The [preparation record](FEATURE_PREPARATION.md) records approval and assessed component identities.

## Initial review

| Contract | Review evidence |
| --- | --- |
| Names and ownership | Compared the eleven pairs programmatically with the released registration strings and SQL reference headings. Every input occurs once, every output has the exact prefix, and the registry check allows other modules. Traced the registration loop, constructor and same-connection backing query. |
| SQL results and failures | Compared the proposed result checks with the reference queries and existing pytest comparisons. The function check allows ties on the documented keys, counts every row, and keeps affinity assertions. Registry and statistics comparisons account for lazy PRAGMA registration. The TEMP compile-option fixture continues to exercise SQLite resolution and SQL parsing. |
| Stored SQL and migration | On the released custom SQLite 3.55.0, confirmed all eleven zero-argument forms. At both trust settings a file containing a view and trigger that referenced an absent module reopened with the same stored SQL. Reading the view and firing the trigger raised a missing-table error. Recreating both in a transaction against the available module succeeded after another reopen. This checked the upgrade procedure using the released names as the working side. The product acceptance test uses the opposite direction. |
| Consumers and release | Cross-checked the root and nested pytest setup, shell/Python examples, stored reads and caller-owned companion views. The specification distinguishes an application table that happens to use an old name from an extension query that needs editing. Release acceptance calls for all eleven migration pairs. |

All local specification links resolve. The review identified no open contract or design decision. Product verification against the prefixed registrations belongs to Phase 6.
