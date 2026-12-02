# SQLite Info Schema handoff

The [main catalog prefix and modules view filter revision](reviews/009_2dec40b-catalog-prefix-and-module-filter/REVISION-REPORT.md) passed Linux GCC and native Windows MSVC verification. The companion catalog uses `is__main_sqlite_schema`. The companion modules view excludes names matching `is__*`, while direct module inspection and statistics report the full registry.

The verified source is the v0.9.2 release candidate.
