# SQL surface coverage results

A-001 completed. The expanded suite collects 113 cases. Splitting the original two parity cases by inventory produces 36 independently reported comparisons. The other 37 additions are new SQL behavior cases, including 16 strict expected failures. All 18 public views and their 18 fixed-name helpers retain their comparisons with the canonical SQL under both trusted_schema settings.

| Review findings | Verification |
| --- | --- |
| F-001, F-002 | Live registration and attachment tests check overloads, module filtering, PRAGMAs, compile option names and values, file paths, and DETACH. Stats checks assert SQLite storage classes, known header values, absence of empty object counts, one row per object kind and distinct function names across arities. |
| F-003 | Fixed expectations exercise ordinary, STRICT, WITHOUT ROWID, virtual, shadow and system tables, generated and hidden columns, metadata NULLs for views, trigger ownership, empty main, and isolation from other schemas. A user name starting with sqliteX distinguishes the literal underscore in the system-object filter. |
| F-004 | Index tests assert key order, expression NULL, direction, collation, uniqueness, partial predicate, automatic index origin and NULL SQL. FK tests cover explicit composite and implicit destinations, independent constraints to the same table, exact and wider matching indexes, reversed or incomplete keys, and an unmatched key. |
| F-005 | **Open product defect.** Six inventories report incorrect main metadata when TEMP shadows a table or view. The two index inventories can also resolve a same-named TEMP index on an unrelated table. Twelve plus four regression cases assert the documented results across the view and helper surfaces. They failed when run with expected-failure handling disabled. Unexpected passes fail CI wherever pytest runs the suite. See [issue 24](https://github.com/pchemguy/SQLiteInfoSchema/issues/24). |
| F-006 | Verified a stored view joining two inventories with trusted_schema off, a rejected write, independent helper rowids, and propagation of a scan error when an invalid view references a missing table. Creating the missing table makes the same query succeed. gcov confirms both xRowid and the sqlite3_step error return executed. |

## Execution

Both Linux runs finished with **97 passed, 16 expected failures**. The C source and canonical reference SQL are unchanged.

| GCC coverage for src/infoschema.c | Executable lines, before → after | Branch outcomes taken, before → after |
| --- | --- | --- |
| Loadable extension, SQLite 3.46.1 | 223/250 → 228/250 (91.20%) | 127/157 → 128/157 (81.53%) |
| Bundled core, SQLite 3.50.4 | 231/261 → 236/261 (90.42%) | 129/163 → 130/163 (79.75%) |

Four isolated loadable builds deliberately broadened the sqlite_* filter, reversed index-column aggregation, removed unmatched foreign keys, or started rowids one position too high. Each corresponding independent test failed on the altered build.

The broadest residual risk in the SQL suite is a mistake shared by the canonical query and implementation outside the independently asserted fixtures. The parity assertions compare unordered rows by multiplicity and allow equal ORDER BY keys to exchange positions while verifying the order of the groups. Native allocation-failure injection and Windows/MSVC verification remain outside this run.
