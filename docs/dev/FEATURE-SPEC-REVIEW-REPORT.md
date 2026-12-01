# Technical review of the main catalog specification

## Current gate

**Ready for delivery planning.** Reviewed the [feature specification](FEATURE-SPEC.md), Git blob `b93259fc1584acf653e9bdc398e732ca5b394a09`, against the [accepted brief](FEATURE.md), `4550c2385f4072e8274cc31b53a202a89dc150dd`, and the [component design](FEATURE_DECOMPOSITION.md), `3af0332640b09be82d1359cf490d643a72d253ba`. The [released specification](SPEC.md) (`a2b4621fd7c631a97886665a853fb76703ec10d9`) and [native query collection](spec/shortcuts.md) (`6cffeecb1a190956a5636edfc3774bc3666ed22c`) supply the compatibility baseline.

| Question | Review evidence |
| --- | --- |
| Is the new SQL exact? | Compared the SQL fence byte-for-byte with the approved brief after removing its comment. Parsed the five visible declarations and compared the successor names in order with the eleven `zName` entries in [the released C source](../../src/infoschema.c). Checked that both the success and first-failure cases require observation at the registration boundary. |
| Can the catalog rowid be distinguished from a scan position? | Ran the exact query with the released custom SQLite 3.55.0 on the [repository fixture](../../infoschema/tests/catalog.sql). Its five rows had catalog rowids `6, 4, 1, 7, 5` in order. Rowid 6 located the first row, `idx_widget_code`. A temporary view over that projection reported `INTEGER, TEXT, TEXT, TEXT, TEXT`. The generic virtual-table column-resolution experiment is recorded in the component design. |
| Are the exclusions and existing interfaces compatible? | A fresh empty main returned zero rows. The populated fixture exercised main, TEMP and attached objects, a literal-underscore near miss and both an automatic and an explicit index. The old `is_indexes` retained its null-SQL automatic index. The native projection included the explicit index. Under a savepoint the native projection gained the new main table, then returned its original tuples after rollback. |
| Can stored users and errors be tested independently? | On the released build, reopened a file with a persistent view and trigger over `is_tables`. At both trust settings, the view, a fired trigger and a caller-attached companion view matched the native main rows. An authorizer denied direct and stored catalog reads with `SQLITE_AUTH`; both paths recovered when permission was restored. The phase repeats these checks on the new table itself. |

Checked the local document links and the separation between the new visible column contract and the existing per-cursor counter. No unresolved specification findings. The experiments exercised the native query, an existing SQLite module, and released Info Schema tables. Product acceptance will run on the build that registers `main_sqlite_schema`.
