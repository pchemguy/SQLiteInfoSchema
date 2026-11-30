# SQLite Info Schema implementation report

All 28 [implementation tasks](../TASKS.md) delivered the eleven read-only shortcuts in the [specification](../SPEC.md). A fresh connection to the custom build can query each by name. The [reference SQL](../spec/shortcuts.md) remains the independent test oracle.

| Phase | Delivered SQL surface | Verification at phase exit |
| --- | --- | --- |
| [1](phases/1/PHASE-REPORT.md) | `funcs`, the shared module, registration and cursor lifetime | 14 pytest checks and the fresh-shell function comparison |
| [2](phases/2/PHASE-REPORT.md) | `databases`, `colls`, `pragmas`, `mods`, `comps` | 21 checks, including independent registries, attachments and option suffixes |
| [3](phases/3/PHASE-REPORT.md) | `tables`, `views`, `indexes`, `triggers` | 33 checks, including stored DDL, automatic-index NULL, rollback and authorizer recovery |
| [4](phases/4/PHASE-REPORT.md) | `stats` and its sixteen ordered measurements | 50 checks on each of two GCC builds, including all eleven shortcuts in both the shell and Python |

## Build and acceptance

GCC 14.2 compiled SQLite 3.55.0 from source ID `2026-11-30 14:15:12 ef847c8d80ea58f86774b432f78a0bcd4a322a72555526876a3cf07d0019c6dd`. The Info Schema-only build used the upstream bare preset with the local hook enabled. The upstream full preset included ICU, stock extensions and the other project hooks. The Conda wrapper checked the actual shared object mapped by its Python 3.14.10 interpreter against the build bytes. Both configurations ran the same [pytest suite](../../../infoschema/tests) from the repository root. [Reproduction commands](../../../tools/README.md)

Two fresh handles exposed all eleven modules with empty main and temporary catalogs. Each shortcut rejected arguments, writes and explicit module creation. The suite compared native rows, order and types, checked per-connection registrations, and reconciled statistics with main and attached database settings. The populated fixture returned two main tables, one view, two indexes and one trigger. SQL and native tests covered independent cursors, restart, early close, allocation, registration, prepare and step failures. All README SQL and Python examples ran. In a separate loadable-extension smoke test, ordinary SQLite 3.46.1 loaded the compiled extension and exposed all eleven modules and sixteen statistics.

## TODO

**WIN-001 — Native Windows verification.** The MSVC preset and hook were reviewed on Linux. The accepted delivery plan allows the GCC run here and retains a native Windows run as a platform check. The Windows build maintainer can resolve it by running the preset and the DLL-backed pytest suite from a Developer Command Prompt and recording the compiler, source ID, loaded DLL and result. [Windows verification issue #38](https://github.com/pchemguy/SQLiteInfoSchema/issues/38)
