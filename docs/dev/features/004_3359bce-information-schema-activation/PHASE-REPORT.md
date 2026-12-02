# Phase 8 — Information schema activation

**Passed.** Reviewed the full change between the [preparation merge](https://github.com/pchemguy/SQLiteInfoSchema/commit/dd94a0948debff558cbf574a973072e9679b6ff3) and the [verified implementation](https://github.com/pchemguy/SQLiteInfoSchema/commit/792f95c59e8ba1b75fed18e4df6fc326e3069da0). The manual and guarded startup paths use the same private routine. The shared virtual-table callbacks and catalog query retain their released behavior. The [milestone report](8.1.md) records the SQL lifecycle, authorization and open-time error evidence.

| Custom build | Repository root | `infoschema/` | Layout without root README |
| --- | --- | --- | --- |
| Linux GCC, default | 95 passed | 95 passed | 94 passed, README example skipped |
| Linux GCC, compile-omitted | 95 passed | 95 passed | 94 passed, README example skipped |
| Windows x64 MSVC, default | 95 passed | 95 passed | 94 passed, README example skipped |
| Windows x64 MSVC, compile-omitted | 95 passed | 95 passed | 94 passed, README example skipped |

Each job used Conda Python 3.14.10 and pytest 9.2.0. Linux built the checkout source with the GCC bare preset, staged each resultant library in the isolated Conda prefix, and verified the mapped `libsqlite3.so.3.54.1` against the build. Its shell was `bin/sqlite3` within each selected build root. Windows built the same source from a Developer Command Prompt and tested the staged `out\bin\sqlite3.exe` and DLL. Python mapped `D:\a\_temp\sqpy\Library\bin\sqlite3.dll`, and the fixture compared it byte-for-byte to the built DLL. Both platforms used SQLite 3.55.0, source ID `2026-12-01 22:23:33 f39db0687e78bd8bf5c45f197ea89fa7cf14ab840676db64e4d0f5dcf2715452`. [Default Windows run](https://github.com/pchemguy/SQLiteInfoSchema/actions/runs/46853640085/job/143364453255) · [Compile-omitted Windows run](https://github.com/pchemguy/SQLiteInfoSchema/actions/runs/46853640085/job/143364453801)

The default startup tests cover an unset or empty process variable, a nonempty variable, a change between opens, a read-only main database and native `SQLITE_NOTADB` propagation for a corrupt file. The Windows test changes the environment through the Win32 API. Both compile-omitted builds retain manual activation. The lifecycle reads native `PRAGMA database_list` to avoid table-valued PRAGMA name shadowing, and compares stored ownership SQL byte-for-byte. An additional GCC/Conda probe confirmed Unicode alias and prefix handling with a UTF-16 main database.

The release inventory check passed all 38 naming vectors and the exact fixed-name pair. It rejected a temporary version-bearing filename, then verified the rebuilt tracked C source and checksum. The SHA-256 of `infoschema.c` is `b97837b296c77d5c26523578260ee60e0993bebe7f07fe5331eb4d67487f0806`. [Release notes](../../../../RELEASE-NOTES.md) · [Implementation report](IMPLEMENTATION-REPORT.md)
