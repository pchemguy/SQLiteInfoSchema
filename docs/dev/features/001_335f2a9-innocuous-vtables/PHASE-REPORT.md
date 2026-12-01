# Phase 5 — Stored-schema reflection

**Passed.** Reviewed the public constructor, fixed SQL definitions, native fault and recovery coverage, view and trigger consumption, documentation and source package. The production diff from v0.4.1 adds three lines in `infoschemaConnect`. Configuration occurs after declaration and before handing the table to SQLite. Failure follows the existing cleanup path. The earlier component review identified separately resolved backing names and application functions. The README describes that behavior and the scope of the declaration.

| Environment | Root pytest | Nested pytest | Build layout without root README |
| --- | --- | --- | --- |
| Linux GCC, Conda Python 3.14.10, pytest 9.2.0 | 72 passed | 72 passed | 71 passed, README example skipped |
| Windows x64 MSVC, Conda Python 3.14.10, pytest 9.2.0 | 72 passed | 72 passed | 71 passed, README example skipped |

GCC used SQLite source ID `2026-12-01 12:28:04 11e29bab479771685ef816043c124ab1115711d1a8e9c529a7b48ee241912517`. MSVC used `2026-12-01 15:31:24 c5534ee6a17edc8bdc72f83024ec67ee2f6ff42f7348d670dbdc55a5d6933910`. The native runner checked out [the verified implementation](https://github.com/pchemguy/SQLiteInfoSchema/commit/fd956eaf40f648fcbf0dee9b9eb8cd42f54c59f9). Both fixtures compare the mapped SQLite library with the actual build. The Windows suite also ran the examples from the MSVC shell and Python. [Native build and test log](https://github.com/pchemguy/SQLiteInfoSchema/actions/runs/46683602199/job/142771373768)

The 22 new cases cover every public shortcut with both trust settings. On the reader's connection, they compare direct results, persistent views, trigger capture and attached companion views. The test owns its temporary schema. The original SQL option-splitting regression passes. A stored read denied by the authorizer surfaces as `SQLITE_AUTH` and succeeds after access is restored. The constructor fault probe checks the original result, null output and a healthy retry. Both core and extension source branches passed a C99 syntax check with warnings treated as errors.

The package gate passed 38 conformance vectors and the exact two-file source inventory. The SHA-256 of `infoschema.c` is `60fb4badcb7302bc157cf6726481c1323f0bebf12209309053e2053a98be4af5`. The [milestone report](5.1.md) and [implementation report](IMPLEMENTATION-REPORT.md) retain the delivery evidence.
