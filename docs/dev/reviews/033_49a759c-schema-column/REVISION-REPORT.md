# Revision 033 verification

## V-001 — Rename the hidden schema column

The full and typed catalogs and stats declare `schema TEXT HIDDEN`. The architecture describes the same positional argument as `schema`. Updated the SQL examples, the migration note, and the tests that inspect and query the column.

The rebuilt SQLite 3.55.0 runtimes passed all 84 focused catalog, stats, and consumer surface tests in both Linux startup configurations. The suite checks the declaration and hidden flag, equality-based schema selection, direct projection, joins, positional arguments, and the visible `SELECT *` results.
