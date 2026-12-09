# Main-catalog PRAGMA lookup verification

A-001 added the literal schema argument `'main'` to five object lookups in the reference SQL and the corresponding embedded SELECTs. Both column inventories, both index inventories, foreign keys and candidate source indexes now report main metadata when a TEMP table, view or index has the same name. The two expected-failure decorators were removed with their assertions retained.

| Linux verification | Result |
| --- | --- |
| Baseline loadable extension, expected-failure handling disabled | All 16 shadowing regressions failed |
| Revised loadable extension on SQLite 3.46.1 | All 16 regressions passed. Full suite passed all 113 cases. |
| Revised bundled core on SQLite 3.50.4 | All 16 regressions passed. Full suite passed all 113 cases. |
| Standalone reference script on SQLite 3.46.1 | All six affected views returned the expected main columns, index metadata, foreign key or candidate index with colliding TEMP objects present. |

Verification used Linux builds. Native Windows/MSVC was not exercised.
