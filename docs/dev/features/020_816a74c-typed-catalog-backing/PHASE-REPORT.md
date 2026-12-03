# Phase 14 verification and release preparation

The four companion views read local instances for their object types. Calls to those instances accept schema names. Omitted, SQL NULL, and empty arguments select main for the companion instances. The views retain their main-schema results and the legacy shortcuts remain available.

Both Linux SQLite 3.55.0 builds passed all 160 pytest tests at both entry points. Both custom shells confirmed the default argument forms and all four helpers against an attached database with trusted schema off. Windows-native execution was outside this run.

The artifact-name checker passed its 38 vectors and accepted the two release candidate basenames. The checksum matched the tracked C source.

- [Delivery milestone #42](https://github.com/pchemguy/SQLiteInfoSchema/milestone/42)
- [Release milestone #43](https://github.com/pchemguy/SQLiteInfoSchema/milestone/43)
