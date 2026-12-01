# SQLite Info Schema implementation report

All 28 [implementation tasks](../TASKS.md) delivered the eleven read-only shortcuts in the [specification](../SPEC.md). A fresh connection to the custom build can query each by name. The [reference SQL](../spec/shortcuts.md) remains the independent test oracle.

| Phase | Delivered SQL surface | Verification at phase exit |
| --- | --- | --- |
| [1](phases/1/PHASE-REPORT.md) | `funcs`, the shared module, registration and cursor lifetime | 14 pytest checks and the fresh-shell function comparison |
| [2](phases/2/PHASE-REPORT.md) | `databases`, `colls`, `pragmas`, `mods`, `comps` | 21 checks, including independent registries, attachments and option suffixes |
| [3](phases/3/PHASE-REPORT.md) | `tables`, `views`, `indexes`, `triggers` | 33 checks, including stored DDL, automatic-index NULL, rollback and authorizer recovery |
| [4](phases/4/PHASE-REPORT.md) | `stats` and its sixteen ordered measurements | 50 checks on each of two GCC builds, including all eleven shortcuts in both the shell and Python |

## Build and acceptance

GCC 14.2 compiled SQLite 3.55.0 from source ID `2026-11-30 14:15:12 ef847c8d80ea58f86774b432f78a0bcd4a322a72555526876a3cf07d0019c6dd`. The Info Schema-only build used the upstream bare preset with the local hook enabled. The upstream full preset included ICU, stock extensions and the other project hooks. The Conda wrapper checked the actual shared object mapped by its Python 3.14.10 interpreter against the build bytes. Both configurations ran the same [pytest suite](../../../infoschema/tests) from the repository root. [Reproduction commands](../../../tool/README.md)

Two fresh handles exposed all eleven modules with empty main and temporary catalogs. Each shortcut rejected arguments, writes and explicit module creation. The suite compared native rows, order and types, checked per-connection registrations, and reconciled statistics with main and attached database settings. The populated fixture returned two main tables, one view, two indexes and one trigger. SQL and native tests covered independent cursors, restart, early close, allocation, registration, prepare and step failures. All README SQL and Python examples ran. In a separate loadable-extension smoke test, ordinary SQLite 3.46.1 loaded the compiled extension and exposed all eleven modules and sixteen statistics.

## Native Windows verification

`sqlite_msbuild_extra.bat` built the x64 shell and DLL with MSVC 14.44.35207 on Windows Server 2022. SQLite reported source ID `2026-11-30 15:07:20 12bcd6764a954cbc021637e47f68fca07dd0439a2b34580541197afee517869e`. The fixture verified that Conda Python 3.14.10 loaded a byte-for-byte copy of the built DLL and that a fresh connection enabled the dispatcher. [Windows build and test log](https://github.com/pchemguy/SQLiteInfoSchema/actions/runs/46470588526/job/142031040877)

Pytest 9.2.0 passed all 50 tests from both the repository root and `infoschema/`. In a build directory without the root README, 49 passed and only the README example test skipped. The GCC/Conda build produced the same results for all three invocations. The maintainer also confirmed the suite passes on their Windows installation. This closes WIN-001. [Verification issue #38](https://github.com/pchemguy/SQLiteInfoSchema/issues/38)

## Phase 5. Stored-schema reflection

Version 0.5.0 adds stored view and trigger access for the existing eleven tables, including companion views in an explicitly attached in-memory database. Linux and native Windows each passed all 72 tests. The [campaign implementation report](../features/001_335f2a9-innocuous-vtables/IMPLEMENTATION-REPORT.md) links the verification evidence and incorporated contracts.
