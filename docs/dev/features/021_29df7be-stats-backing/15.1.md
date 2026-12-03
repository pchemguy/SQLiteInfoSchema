# Milestone 15.1. Stats instance and view

The companion stats view now reads a local helper for the main database. Direct helper calls can select an attached schema or temp. Native PRAGMA statements supply header values, journal mode, and inventory counts. The selected catalog supplies object counts.

Both Linux SQLite 3.55.0 build variants passed 165 pytest cases at both entry points. Checks covered schema defaults and overrides, quoted names, native measurements and types, connection scope, correlated scans, rollback, authorizer failures, trusted-schema compatibility, shadowing, and recovery from failed activation.

[Delivery milestone #45](https://github.com/pchemguy/SQLiteInfoSchema/milestone/45)
