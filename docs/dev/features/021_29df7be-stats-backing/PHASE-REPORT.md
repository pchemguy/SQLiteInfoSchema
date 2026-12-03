# Phase 15 verification and release preparation

The companion stats view reads `_stats` for main. Calls to the helper can select a schema for its headers, journal mode, and catalog counts. Inventory measurements use native PRAGMAs and describe the connection. The legacy shortcut retains its existing behavior.

Both Linux SQLite 3.55.0 builds passed all 165 pytest tests at both entry points. Both shells exercised the defaults and an explicit attached schema with trusted schema disabled. The shell probe verified that these scans did not register the table-valued wrappers it checked. Windows-native execution was outside this run.

The artifact-name checker passed all 38 vectors and accepted the two release candidate names. The checksum matched the tracked source.

- [Delivery milestone #45](https://github.com/pchemguy/SQLiteInfoSchema/milestone/45)
- [Release milestone #46](https://github.com/pchemguy/SQLiteInfoSchema/milestone/46)
