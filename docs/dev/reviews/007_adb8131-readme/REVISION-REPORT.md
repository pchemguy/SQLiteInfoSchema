# README revision verification

A-001 reorganized the README around the first query, the two-part view reference, activation, DB Browser, architecture, build integration and the C source guide. The reference gives each inventory a linkable entry and lists the stats metrics. The worked examples link the canonical SQL and the pictures-and-collections schema. The build section identifies SQLiteExtensionTemplate as the baseline and links the main SQLite-ICU-MinGW harness and both platform guides.

On Linux, the five README SQL blocks ran against the loadable extension on SQLite 3.46.1 and the bundled core on SQLite 3.50.4. The checks verified the foreign-key candidate before and after creating its index, generated column labels, custom activation from the default attachment, and the return to default names. They compared all 18 view entries and their column lists with live results, checked stats keys with the fixture, ran the standalone reference script, loaded the sample data, and validated local links and section anchors. The documented Linux extension build succeeded, and both pytest runs passed all 113 cases.

The DB Browser notes were checked against both V1 fixes, the current C implementation and the existing desktop verification report. The external baseline and both harness guides were inspected. Native Windows compilation and fresh desktop runs were outside this documentation revision.

## A-002 — GUI detach in DB Browser 3.13.1

The README now identifies the client version, the Detach Database action, the SQL workaround and the maintainer's successful GUI check with nightly 3.13.99. The V1 README records the SQL detach sequence. Its read-only probe and savepoint reports cover separate defects. The reviewed V1 records did not identify an upstream commit for this GUI crash.

The documented SQL detach and attachment-list check succeeded for both the default name and a custom name against the current loadable extension (SQLite 3.46.1) and bundled core (3.50.4) on Linux. Both connections reactivated successfully. The nightly GUI result comes from the maintainer's check.

The DB Browser downloads page lists 3.13.1 as the current stable release and provides the separate nightly channel. The README explicitly identifies the stable release as affected.

The maintainer identified the GUI defect: the client retains table references when the database is detached. The README explains why using a stale reference crashes the application.

## A-003 — Browse Data refresh and the upstream fix

The supplied Linux observations distinguish a SELECT in Execute SQL from opening the same attached view in Browse Data. They include successful controls and reproduction with an ordinary attached view on stock SQLite. Compared the 3.13.1 implementation of getTableByName() with [upstream commit 37dcb65](https://github.com/sqlitebrowser/sqlitebrowser/commit/37dcb65c7845f32f9e13bb949c0248e6bea5de7f). It guards the missing schema before accessing the map. The README keeps only the crashing case, cause, workaround and fixed build. The maintainer supplied the GUI observations. The SQL workaround was rechecked with both extension modes.
