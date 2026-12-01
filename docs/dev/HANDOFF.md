# SQLite Info Schema handoff

The v0.5.0 feature configures every public reflection table as innocuous in the shared constructor. A reopened stored view, a firing persistent trigger and a caller-created view in an attached in-memory `info_schema` can read those tables at both trust settings. The current module operates on the caller's connection. The planned in-memory attachment and companion-view creation are a future expansion.

All 72 tests passed from both entry points on Linux GCC and Windows x64 MSVC. An isolated build layout without the root README passed 71 tests and skipped its documentation example. The [phase report](features/001_335f2a9-innocuous-vtables/PHASE-REPORT.md) contains the source IDs and [native Windows verification](https://github.com/pchemguy/SQLiteInfoSchema/actions/runs/46683602199/job/142771373768). The [main task list](TASKS.md) owns T-029 through T-031. The [campaign archive](features/001_335f2a9-innocuous-vtables/README.md) retains the design and reviews.

The version and complete release message are in [VERSION](../../VERSION) and [RELEASE-NOTES.md](../../RELEASE-NOTES.md). The release evidence uses the verified integration on main, the corresponding annotated tag and the two stable source assets. [v0.5.0 release](https://github.com/pchemguy/SQLiteInfoSchema/releases/tag/v0.5.0)
