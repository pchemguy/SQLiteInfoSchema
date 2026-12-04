SQLite Info Schema v0.18.0 removes all twelve built-in `is__*` reflection shortcuts. Run `SELECT isa();` and query the companion views, for example `SELECT * FROM information_schema.functions;`. The [migration guide](https://github.com/pchemguy/SQLiteInfoSchema/blob/v0.18.0/README.md#upgrade-from-legacy-shortcuts) maps every retired name and explains how to migrate persistent views and triggers to same-schema `pragma_schema` instances.

The statistics module count includes every registered module on the calling connection. The `isa()` view prefix is used verbatim, including `is__` and case variants. The companion views and named helpers still work under either `trusted_schema` setting.

The release includes `infoschema.c` and its SHA-256 checksum. All 164 pytest tests passed on Linux with automatic activation enabled and with it compiled out. Native Windows tests were outside this run.
