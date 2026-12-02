# Preparation for information schema activation

## Identity and request

| Item | Record |
| --- | --- |
| Campaign | `004_3359bce` |
| Baseline | [`main` at `3359bce`](https://github.com/pchemguy/SQLiteInfoSchema/commit/3359bced558496d69e58f6372d53d9be9d7631f5), following [v0.7.0](https://github.com/pchemguy/SQLiteInfoSchema/releases/tag/v0.7.0). The intervening changes affect the [exploration note](../../../ai-logs/info_schema.md). |
| Preparation and target | `design-docs/004_3359bce-information-schema-activation` into `main` |
| Intended implementation branch | `feature/004_3359bce-information-schema-activation` from the eventual preparation merge |
| Reserved archive | `docs/dev/features/004_3359bce-information-schema-activation/` |
| Tracking | [Preparation milestone 23](https://github.com/pchemguy/SQLiteInfoSchema/milestone/23) with nine issue associations, [#75](https://github.com/pchemguy/SQLiteInfoSchema/issues/75) through [#83](https://github.com/pchemguy/SQLiteInfoSchema/issues/83) |
| Stage ownership | [Feature documentation tasks](FEATURE_DOCS_TASKS.md) |

The maintainer requested a DIRECTONLY SQL function named `isa`, a shared C activator with SQLite-style status and message, two saved settings, case-insensitive text `'NULL'` reset, conditional automatic attachment, and one view over `main_sqlite_schema`. The [exploration note](../../../ai-logs/info_schema.md) preserves the SQL sketch and the original lifecycle sequence.

## Mode and next stage

The opening began in interactive mode. The maintainer replied “Accepted. Switch to autodoc” to the revised brief. This selects one autodoc pass through FDOCS-008. The next human checkpoint is [final package review #83](https://github.com/pchemguy/SQLiteInfoSchema/issues/83). No product phase is active.

## Automatic activation decision

The maintainer replaced compile-time opt-in with a compile-time omission and a process environment override tested within the remaining automatic block. The revised brief uses the ASCII spelling `OMIT` for both names, in line with SQLite’s compiler flag convention and shell examples. It proposes treating any nonempty value as a runtime opt-out and reading it anew at each connection open. On Windows the implementation must observe updates to the current process environment, including changes made by a host using the Win32 environment APIs.

## Stage evidence

| Stage | Source and verification |
| --- | --- |
| FDOCS-001 | Inspected the [current source](../../../../src/infoschema.c) (blob `94e59a61fb0aed93dc6b6fc15e4df5bf3e3613f7`), its [SQL contract](../../SPEC.md), and the [Phase 7 archive](../003_47cded7-main-sqlite-schema/README.md). The existing extension registers the needed reflection vtab and leaves attachment to the caller. Verified the prior release and clean scope, reused the [project disclosure](../../../../AI_DISCLOSURE.md), and read back all nine tracking objects against template blob `03e686cc069a37e46b0b5d7db2a008bd7c22e830`. |
| FDOCS-002 (proposal) | The [feature brief](FEATURE.md), current blob `64c0b2acccab6d436e4cc2258fba64d4538bbb9b`, was presented for human review. Verified the requested routine placement and initialization path against the source. A SQLite probe reproduced expression evaluation for `name=value`, passed bind parameters positionally, and attached an in-memory database from a scalar callback. The maintainer clarified that any valid nonempty argument (`len > 0`) supplies its value. The brief records this correction and retains the proposal for omitted and empty arguments, per-connection ownership, reset with an absent attachment, prefix concatenation, and SQLite result reporting. The [first proposal](https://github.com/pchemguy/SQLiteInfoSchema/blob/434358fad46e755ea6fc6a5cb2da4edc1b0ce758/docs/dev/FEATURE.md) used compile-time opt-in. The revised proposal checks the default, compile-time omission, runtime opt-out and manual activation independently. [Review #76](https://github.com/pchemguy/SQLiteInfoSchema/issues/76) tracked the proposal. |
| FDOCS-002 | The maintainer accepted the [published brief](https://github.com/pchemguy/SQLiteInfoSchema/blob/77d53ae869b911047da29f9a046a56951a557b7a/docs/dev/FEATURE.md), blob `64c0b2acccab6d436e4cc2258fba64d4538bbb9b`, and selected autodoc. The approved scope includes valid arguments with `len > 0`, connection-local settings, the first companion view, and default automatic activation with two opt-outs. [Brief review #76](https://github.com/pchemguy/SQLiteInfoSchema/issues/76). |
| FDOCS-003 | The [architecture](FEATURE_ARCHITECTURE.md) reuses the released module/cursor and generated dispatcher, and adds a connection-owned activation path. Reviewed [source](../../../../src/infoschema.c) blob `94e59a61fb0aed93dc6b6fc15e4df5bf3e3613f7` and [main architecture](../../ARCHITECTURE.md) blob `59e664a1d101b0bd4d9d9575e7dda22ca846169e`. A SQLite 3.46.1 auto-extension callback attached memory and created a view before the fresh handle was returned. [Architecture #77](https://github.com/pchemguy/SQLiteInfoSchema/issues/77) |
| FDOCS-004 | The [component design](FEATURE_DECOMPOSITION.md) assigns both callers, error ownership, saved settings and attachment identity. Compared the [released decomposition](../../DECOMPOSITION.md) blob `e66670f4dcc52881f389012c54a845c914361ba1` and ran SQLite 3.46.1 probes for view SQL comments, external replacement, blocked detach and transaction rollback. Chose a token in the single view and autocommit for attachment-changing calls. [Component review #78](https://github.com/pchemguy/SQLiteInfoSchema/issues/78) |
| FDOCS-005 | The [specification](FEATURE-SPEC.md) and [technical review](FEATURE-SPEC-REVIEW-REPORT.md) record the SQL contract, attachment state transitions, error behavior, and activation matrix. Checked the approved scope and current dispatcher and identified the exact follow-up product checks. [Specification #79](https://github.com/pchemguy/SQLiteInfoSchema/issues/79) |
| FDOCS-006 | The [Phase 8 strategy](FEATURE-PLAN.md) and [technical review](FEATURE-PLAN-REVIEW-REPORT.md) cover one delivery milestone, a phase review, and v0.8.0 from the verified integration. Compared their exits with all specification acceptance groups and the Phase 7 predecessor. [Strategy review #80](https://github.com/pchemguy/SQLiteInfoSchema/issues/80) |
| FDOCS-007 | The [repository layout](FEATURE-PLAN.md#repository-layout) allocates C ownership, both build routes, SQL and native tests, current documentation, and release evidence. [Plan review revision 1](FEATURE-PLAN-REVIEW-REPORT.md#revision-1--repository-layout) traces the existing test sites that assume no automatic attachment. [Layout #81](https://github.com/pchemguy/SQLiteInfoSchema/issues/81) |
| FDOCS-008 | The [three Phase 8 tasks](FEATURE-TASKS.md) and [technical review](FEATURE-TASKS-REVIEW-REPORT.md) assign the manual lifecycle, startup behavior, integration and release checks. Parsed the hierarchy, milestones and prerequisites against the completed main list and the feature plan. The [handoff](../../HANDOFF.md) records the stop before final package review. [Task review #82](https://github.com/pchemguy/SQLiteInfoSchema/issues/82) |
| FDOCS-009 | The maintainer approved final package review and implementation. The [package review](FEATURE-QC-REPORT.md) passed for the published sources and Phase 8 task exits. [Final review #83](https://github.com/pchemguy/SQLiteInfoSchema/issues/83) |
