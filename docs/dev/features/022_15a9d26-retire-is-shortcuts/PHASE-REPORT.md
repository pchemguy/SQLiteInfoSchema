# Phase 16 verification and release

The initializer registers a single Info Schema module and the three activation arities. All twelve former module registrations are absent from fresh connections. The native module count includes application registrations. The activation prefix is preserved exactly.

SQLite 3.55.0 source ID `2026-12-03 21:45:30 11052f14bb7032e359c1d874322142a8e8214d0d0bc01fe00e2f9099ecc67beb` was built with GCC both with automatic activation and with `SQLITE_OMIT_INFOSCHEMA_AUTOACTIVATE`. Each build passed all 164 pytest tests from both the repository root and `infoschema/`, including all three native C probes. The shell checks covered the retired module names, the full stats module count, literal custom prefixes after detach, and named schema reads with trusted schema disabled. Native Windows execution was outside this run.

The release artifact checker passed 38 contract vectors and approved the two candidate asset names. The SHA-256 checksum matched the tracked source.

- [Delivery milestone #48](https://github.com/pchemguy/SQLiteInfoSchema/milestone/48)
- [Release milestone #49](https://github.com/pchemguy/SQLiteInfoSchema/milestone/49)
- [Release v0.18.0](https://github.com/pchemguy/SQLiteInfoSchema/releases/tag/v0.18.0)
