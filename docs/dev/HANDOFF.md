# SQLite Info Schema handoff

The [catalog and statistics companion views revision](reviews/011_15155e5-catalog-companion-views/REVISION-REPORT.md) is verified for v0.10.0. The type-specific catalog views and `stats` use the matching `is__*` virtual tables. The counts in `is__stats` use the virtual table inventories and their filters. [GitHub issue #104](https://github.com/pchemguy/SQLiteInfoSchema/issues/104)
