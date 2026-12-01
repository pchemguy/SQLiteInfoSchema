# Innocuous virtual tables — feature preparation

## Identity and scope

| Item | Record |
| --- | --- |
| Campaign | `001_335f2a9`, innocuous Info Schema virtual tables |
| Creation parent and preparation target | `main` at [`335f2a93aba9a309a2acec4763b18ae8ea272d7e`](https://github.com/pchemguy/SQLiteInfoSchema/commit/335f2a93aba9a309a2acec4763b18ae8ea272d7e), released as [v0.4.1](https://github.com/pchemguy/SQLiteInfoSchema/releases/tag/v0.4.1) |
| Preparation branch | `design-docs/001_335f2a9-innocuous-vtables` |
| Planned implementation parent and branch | `main` after preparation integration, then `feature/001_335f2a9-innocuous-vtables` |
| Reserved archive location | `docs/dev/features/001_335f2a9-innocuous-vtables/` |
| GitHub preparation tracking | [Milestone 14](https://github.com/pchemguy/SQLiteInfoSchema/milestone/14), issues [#39](https://github.com/pchemguy/SQLiteInfoSchema/issues/39) through [#47](https://github.com/pchemguy/SQLiteInfoSchema/issues/47) |

The maintainer requested a feature campaign to call `sqlite3_vtab_config(db, SQLITE_VTAB_INNOCUOUS)` in `xConnect` or `xCreate` for every Info Schema virtual table and selected SDD Manager autodoc. The [project brief](../../PROJECT.md), [architecture](../../ARCHITECTURE.md), [specification](../../SPEC.md) and [reflection queries](../../spec/shortcuts.md) describe the accepted baseline. [Preparation tasks](FEATURE_DOCS_TASKS.md) own the checkoffs.

## Pass and decisions

This is one autodoc pass covering the innocuous virtual-table declaration. The maintainer reviews the feature brief first. Its acceptance preapproves the subsequent document checkpoints through FEATURE-TASKS. Each applicable technical review still runs. The pass ends after FDOCS-008, before the whole-package review at FDOCS-009.

The released source registers all shortcut definitions with one module and supplies only `infoschemaConnect` as its constructor. The proposed design uses that callback for the requested SQLite option. The [feature brief](FEATURE.md) proposes uniform configuration and identifies the metadata visible to persistent schema objects. Its acceptance criteria include the trust review of backing queries and propagation of authorizer denials. [Current C source](https://github.com/pchemguy/SQLiteInfoSchema/blob/335f2a93aba9a309a2acec4763b18ae8ea272d7e/src/infoschema.c)

## Stage evidence

| Stage | Evidence |
| --- | --- |
| FDOCS-001 | Verified the released baseline, the available feature identity and the existing manual provenance setup. Read back the open milestone and the exact nine campaign-qualified issues, their task markers and milestone associations before creating the preparation branch. The task list derives from the [pinned preparation template](https://github.com/pchemguy/SQLiteInfoSchema/blob/335f2a93aba9a309a2acec4763b18ae8ea272d7e/.agents/plugins/sdd-manager/assets/FEATURE_DOCS_TASKS_TEMPLATE.md). |
| FDOCS-002 | The maintainer accepted [FEATURE.md](FEATURE.md), Git blob `1dfc6005d4dc1953fde6af427f6ea866dfbfbe00`, approved the whole-package QC checkpoint, and requested implementation after documentation. This approval covers the documented autodoc pass and the implementation handoff. [Brief review issue #40](https://github.com/pchemguy/SQLiteInfoSchema/issues/40) |

FDOCS-001 was [published](https://github.com/pchemguy/SQLiteInfoSchema/commit/9a55e7c4bacfb2112fb10e25b60f2764f5089c24) and [closed as completed](https://github.com/pchemguy/SQLiteInfoSchema/issues/39). The accepted brief requires a review of backing names and application callbacks before delivery.

FDOCS-003 accepted the [feature architecture](FEATURE_ARCHITECTURE.md) under the approved autodoc pass. The shared constructor, connection ownership, independent cursors and trust boundary apply to every shortcut. The baseline section records the GCC custom-build checks. FDOCS-004 owns the choice of backing sources and the existing TEMP substitution behavior.

The maintainer selected SQL for compile-option parsing and identified the future `info_schema` views as consumers. The [component design](FEATURE_DECOMPOSITION.md) records this decision, the existing test evidence and the attached-schema acceptance case. [FDOCS-004](https://github.com/pchemguy/SQLiteInfoSchema/issues/42)

The branch and active files in `docs/dev/` belong to this campaign. The accepted project documents and the [main handoff](https://github.com/pchemguy/SQLiteInfoSchema/blob/335f2a93aba9a309a2acec4763b18ae8ea272d7e/docs/dev/HANDOFF.md) remain the baseline for later comparison.

**FDOCS-004 completed.** Accepted the shared constructor, existing SQL projections and the reviewed lookup behavior for the maintainer’s stated scope. Future in-memory companion views consume the public vtables. The current extension opens no schemas. [Tracking issue](https://github.com/pchemguy/SQLiteInfoSchema/issues/42)

**FDOCS-005 completed.** [Specification](FEATURE-SPEC.md) requirements FS-1 through FS-5 passed [technical review](FEATURE-SPEC-REVIEW-REPORT.md) under the approved documentation pass. [Tracking issue](https://github.com/pchemguy/SQLiteInfoSchema/issues/43)

**FDOCS-006 completed.** The [delivery plan](FEATURE-PLAN.md) and [review](FEATURE-PLAN-REVIEW-REPORT.md) place implementation, SQL consumption and release in phase 5. [Tracking issue](https://github.com/pchemguy/SQLiteInfoSchema/issues/44)

**FDOCS-007 completed.** Accepted the [layout](FEATURE-PLAN.md#repository-layout) and rechecked the [combined plan review](FEATURE-PLAN-REVIEW-REPORT.md). [Tracking issue](https://github.com/pchemguy/SQLiteInfoSchema/issues/45)

**FDOCS-008 completed.** The [product task list](FEATURE-TASKS.md) and its [review](FEATURE-TASKS-REVIEW-REPORT.md) complete the selected pass. Final package review is separately preapproved. [Tracking issue](https://github.com/pchemguy/SQLiteInfoSchema/issues/46)

**FDOCS-009 completed.** [Final package QC](FEATURE-QC-REPORT.md) passed. The maintainer's explicit approval covers final QC and execution after the verified preparation merge and phase activation. [Tracking issue](https://github.com/pchemguy/SQLiteInfoSchema/issues/47)
