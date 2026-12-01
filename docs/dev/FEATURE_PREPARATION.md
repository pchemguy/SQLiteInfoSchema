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

The maintainer requested a feature campaign to call `sqlite3_vtab_config(db, SQLITE_VTAB_INNOCUOUS)` in `xConnect` or `xCreate` for every Info Schema virtual table and selected SDD Manager autodoc. The [project brief](PROJECT.md), [architecture](ARCHITECTURE.md), [specification](SPEC.md) and [reflection queries](spec/shortcuts.md) describe the accepted baseline. [Preparation tasks](FEATURE_DOCS_TASKS.md) own the checkoffs.

## Pass and decisions

This is one autodoc pass covering the innocuous virtual-table declaration. The maintainer reviews the feature brief first. Its acceptance preapproves the subsequent document checkpoints through FEATURE-TASKS. Each applicable technical review still runs. The pass ends after FDOCS-008, before the whole-package review at FDOCS-009.

The released source registers all shortcut definitions with one module and supplies only `infoschemaConnect` as its constructor. The proposed design uses that callback for the requested SQLite option. The [feature brief](FEATURE.md) proposes uniform configuration and identifies the metadata visible to persistent schema objects. Its acceptance criteria include the trust review of backing queries and propagation of authorizer denials. [Current C source](https://github.com/pchemguy/SQLiteInfoSchema/blob/335f2a93aba9a309a2acec4763b18ae8ea272d7e/src/infoschema.c)

## Stage evidence

| Stage | Evidence |
| --- | --- |
| FDOCS-001 | Verified the released baseline, the available feature identity and the existing manual provenance setup. Read back the open milestone and the exact nine campaign-qualified issues, their task markers and milestone associations before creating the preparation branch. The task list derives from the [pinned preparation template](https://github.com/pchemguy/SQLiteInfoSchema/blob/335f2a93aba9a309a2acec4763b18ae8ea272d7e/.agents/plugins/sdd-manager/assets/FEATURE_DOCS_TASKS_TEMPLATE.md). |
| FDOCS-002 | [FEATURE.md](FEATURE.md), Git blob `1dfc6005d4dc1953fde6af427f6ea866dfbfbe00`, is proposed for the maintainer’s first approval. It covers the shared callback, persisted view and trigger access, both trust settings, data exposure and authorization. [Brief review issue #40](https://github.com/pchemguy/SQLiteInfoSchema/issues/40) stays open until acceptance is recorded. |

FDOCS-001 was [published](https://github.com/pchemguy/SQLiteInfoSchema/commit/9a55e7c4bacfb2112fb10e25b60f2764f5089c24) and [closed as completed](https://github.com/pchemguy/SQLiteInfoSchema/issues/39). The current decision is acceptance or revision of the proposed brief. After acceptance, FDOCS-003 assesses the existing architecture.

The branch and active files in `docs/dev/` belong to this campaign. The accepted project documents and the [main handoff](https://github.com/pchemguy/SQLiteInfoSchema/blob/335f2a93aba9a309a2acec4763b18ae8ea272d7e/docs/dev/HANDOFF.md) remain the baseline for later comparison.
