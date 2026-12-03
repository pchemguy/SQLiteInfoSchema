# SQLite Info Schema handoff

The [catalog companion views revision](reviews/011_15155e5-catalog-companion-views/REVISION-PLAN.md) is open from `15155e5c4cc9a43fea0c84e2d8a9748cf1be6910` on `revision/011_15155e5-catalog-companion-views` and targets `main`. The current scope keeps the four catalog virtual tables, removes the catalog predicate macros, applies the reserved-name filter to the table and index virtual tables, and adds a companion view over each virtual table. Implementation is pending. [GitHub issue #104](https://github.com/pchemguy/SQLiteInfoSchema/issues/104)
