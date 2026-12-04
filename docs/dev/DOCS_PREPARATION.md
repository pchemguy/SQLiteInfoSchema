# Main documentation preparation

This record covers the original main documentation preparation. See the [current design](PROJECT.md) and [current package review](https://github.com/pchemguy/SQLiteInfoSchema/blob/b4a2127ab6aeae6031b6df0f7fe2e741102d4661/docs/dev/DOCS-QC-REPORT.md) for the active package.

## Original scope and decisions

The maintainer requested development of the project with human document reviews. Preparation uses the SDD Manager default of one interactive pass. No future document has advance approval. The maintainer authorized routine repository operations and GitHub tracking throughout development. GitHub milestone [sdd-docs-main](https://github.com/pchemguy/SQLiteInfoSchema/milestone/1) covers preparation. Each implementation phase requires its own verified tracking before work begins.

| Source | Decision |
| --- | --- |
| Project request | Expose eleven read-only SQL shortcuts named `databases`, `tables`, `views`, `indexes`, `triggers`, `funcs`, `colls`, `mods`, `pragmas`, `comps`, and `stats`. The supplied reflection queries define their intended coverage, columns, and scan order. |
| Maintainer clarification | Build the extension into custom SQLite. Standalone loadable extension delivery is outside the project scope. |
| Maintainer clarification | Use the existing C entry points. All SQL object registration calls belong inside `infoschemaInit(sqlite3 *db)`. The built-in entry point `sqlite3InfoschemaInit` delegates to it. |
| Project instructions | New development utilities belong in `tools/` by default. Document their purpose, invocation, inputs, outputs, dependencies, and side effects. |
| Maintainer direction at layout approval | When pytest needs a Linux Python environment with custom SQLite, use the [SQLite-ICU-MinGW GCC and Conda protocol](https://github.com/pchemguy/SQLite-ICU-MinGW/tree/master/Current/GCC). Verify that the tested build includes this repository's Info Schema source. |

[DOCS_TASKS.md](DOCS_TASKS.md) owns the preparation task list. The maintainer has accepted the brief, architecture, component decomposition, specification with its reference SQL, delivery plan, repository layout, and implementation task list. The implementation range is pending.

## DOCS-001 initialization

- The verified base is `main` at `9262eb89d053f03e5b1cdeb52406236b7d76370f`. All four root files already existed. Their Git blobs match that base byte for byte. Nothing required copying at the repository root.
- The retained files are [AGENTS.md](../../AGENTS.md), [AI_DISCLOSURE.md](../../AI_DISCLOSURE.md), [SDD-MANAGER.md](../../SDD-MANAGER.md), and [SKILL_DISCOVERY_PROTOCOL.md](../../SKILL_DISCOVERY_PROTOCOL.md). This all-present result permits preparation to continue.
- Manual provenance was already established on `main` in `ca1e3d6`. The maintainer removed the working copy of the empty template in `3c6f7c2` and added the project record in `dc223ed`. The original template is still in the [bundled package](../../.agents/plugins/sdd-manager/assets/ai-logs/EXPLORE_DRIVE_TEMPLATE.md). The `design-docs/ai-logs` branch was established at the verified base, preserving that history. No new scaffold commit or merge was needed.
- Before establishing either preparation branch, GitHub readback verified milestone 1 and all nine linked issues, including exact titles, task markers, brief text, milestone membership, and open state. The preparation task list comes from the repository's SDD Manager 0.16.5 template. [HANDOFF.md](https://github.com/pchemguy/SQLiteInfoSchema/blob/b4a2127ab6aeae6031b6df0f7fe2e741102d4661/docs/dev/HANDOFF.md) records the starting branch and next checkpoint.

## Accepted project brief

[PROJECT.md](PROJECT.md) was accepted when the maintainer replied “Accept” to the first-pass DOCS-002 proposal on 30 November 2026. The accepted document is the exact Git blob `89aedf5bace992ea60e703eca451eac7cdaeb716` published in `edfb2727126b8f0e7b65ef77cf9909fa58398314`. It covers all eleven shortcuts, all sixteen measurements in `stats`, built-in delivery, and registration exclusively inside `infoschemaInit`.

The accepted scope uses the main schema for the four catalog listings and their counts, sorts `tables` by the catalog's `name` column, excludes the literal `sqlite_` prefix from tables, and splits compile options at the first `=`. Before review, checks on SQLite 3.53.1 exercised the reference queries with a main, temporary, and attached database, an implicit index, overloaded functions, and a connection-local collation. The corrected queries returned the expected rows and storage classes.

## Accepted architecture

[ARCHITECTURE.md](ARCHITECTURE.md) was accepted when the maintainer replied “ok” to the DOCS-003 review request on 30 November 2026. The approved first-pass document is Git blob `f0818ec04d8fbff4893ce9026d2aafc0736891b6` at proposal commit `97e71db7a0aea8917160eef7b92d70198a5a42bc`. The design registers one shared eponymous-only module under eleven names. Each name supplies a fixed definition, and each cursor runs its own statement on the caller's connection. SQLite handles outer filtering and sorting. Catalog listings and counts share their selection predicates.

The repository's Tcl generator recognized the existing entry point in a disposable copy of `src/infoschema.c` and emitted a call guarded by `SQLITE_ENABLE_INFOSCHEMA`. The staged source and generated dispatcher passed a C syntax check with the SQLite 3.53.1 header. Preprocessing with `SQLITE_CORE` produced identical C before and after staging. Separate SQLite 3.53.1 connections confirmed the connection scope of function registrations and attachments. Native queries also checked main-schema selection, `NULL` autoindex SQL, and ordinary table-name precedence over an eponymous module. These checks exercise the existing build inputs and SQLite behavior. End-to-end verification of the eleven shortcuts belongs to implementation.

## Accepted component decomposition

The maintainer replied “ok” to the DOCS-004 review request on 30 November 2026, accepting [DECOMPOSITION.md](DECOMPOSITION.md) and its inline model and API design. The accepted first-pass Git blob is `a0da40f4680076072e50f60d338c6a6c75c24d26` at proposal commit `bef84a6f13a31475f3696438368f699e9cca1da6`. It specifies the dispatcher's C interface, registration inside `infoschemaInit`, the immutable shortcut definition, the connected table, and the cursor. Each scan owns a fresh prepared statement and exposes one-based row IDs. The definitions preserve the native PRAGMA column declarations.

On SQLite 3.53.1, inspection confirmed untyped visible columns for the five PRAGMA shortcuts and TEXT declarations for the four schema projections. A native one-argument function matched `narg = 1` and did not match `narg = '1'`. Separate statements on one connection advanced independently, and closing one preserved the other's position. The native queries also preserved NULL autoindex SQL and integer/text result types. The SQLite callback declarations and column-value interface were checked against the proposed design. Extension behavior will be exercised during implementation.

## Accepted specification and reference SQL

The maintainer replied “OK” to the DOCS-005 review request on 30 November 2026, accepting [SPEC.md](SPEC.md), blob `0a3f617c68818c3c446afdf9a2a36b6bacbc7654`, and its [shortcut reference queries](spec/shortcuts.md), blob `83e857e632a82f9fcf12b15591ec9df563cbeb95`, as published in `7df2cfe81460d8f2c38ab7454ca2ba3b96da670f`. The root owns the SQL, lifecycle, and error guarantees and end-to-end acceptance. The linked reference owns the eleven query projections and the sixteen ordered statistics. [DECOMPOSITION.md](DECOMPOSITION.md) owns the accepted model and API design.

The [SPEC conformance review](https://github.com/pchemguy/SQLiteInfoSchema/blob/b4a2127ab6aeae6031b6df0f7fe2e741102d4661/docs/dev/SPEC-REVIEW-REPORT.md), blob `86ed7a1e6363b7497982fb720344f677dbab2333`, records a Ready technical result. Two findings were corrected and rechecked. All eleven native reference queries passed in three connection scenarios on SQLite 3.53.1. The decomposition acceptance is recorded in `4beb14bef204b6251e55d7adc4031a6b98325356`. GitHub readback confirmed [DOCS-004](https://github.com/pchemguy/SQLiteInfoSchema/issues/4) closed as completed.

The [DOCS-005 acceptance](https://github.com/pchemguy/SQLiteInfoSchema/commit/b3ed60c812b7042f2456751cfbbcb8e9fcfb73c9) was published and its branch, parent, tree, and three reviewed blobs were verified. GitHub readback confirmed [issue #5](https://github.com/pchemguy/SQLiteInfoSchema/issues/5#issuecomment-7278176100) closed as completed in the documentation milestone.

## Accepted delivery plan

On 30 November 2026 the maintainer replied “OK” to the DOCS-006 review request, accepting the [delivery plan](PLAN.md), Git blob `ffe7836ed96a9c02a7d29be8357b4096045ae806`, at [proposal commit 35b6c41](https://github.com/pchemguy/SQLiteInfoSchema/commit/35b6c41fa691a8fbe842362d4394a4c64886ec4a). The first phase delivers `funcs` in the custom shell and library. The second adds five connection and build inventories. The third adds four main-schema listings. The fourth delivers all sixteen `stats` measurements together. The plan assigns the first built-in build and registration check to the first working shortcut. It uses the accepted initializer and SQL contracts throughout.

The [strategy review at acceptance](https://github.com/pchemguy/SQLiteInfoSchema/blob/a3396b658ac9fd62e22ddbcf48d2434c11f2e20f/docs/dev/PLAN-REVIEW-REPORT.md), Git blob `7e4d2afb655e8a23123fedbc311da1a93a478819`, records a Ready result for the strategy. Two findings were corrected and rechecked. The phase map covers all eleven reference queries, with two, three, two, and one delivery milestones respectively and a separate final review in each phase.

The [DOCS-006 acceptance](https://github.com/pchemguy/SQLiteInfoSchema/commit/a3396b658ac9fd62e22ddbcf48d2434c11f2e20f) was published and its branch, parent, tree, plan, and strategy review were verified. GitHub readback confirmed [issue #6](https://github.com/pchemguy/SQLiteInfoSchema/issues/6#issuecomment-7278750691) closed as completed in the documentation milestone.

## Accepted repository layout

The maintainer replied “OK” on 30 November 2026, accepting the DOCS-007 [repository layout](layout.md), Git blob `e627e21cc9cd33df952593db8aa0dfbe4e8679f2`, at [proposal commit 3debe52](https://github.com/pchemguy/SQLiteInfoSchema/commit/3debe520f1e9b211677f462f0817100b1ca6c281). The layout assigns implementation definitions and registrations to the existing C source, build selection to the root preset, and staging to a root `sqlite_ext_infoschema.bat` hook. It places SQL and native test fixtures under the directory selected by `infoschema/pytest.ini`. The [contributor guidance at approval](https://github.com/pchemguy/SQLiteInfoSchema/blob/3debe520f1e9b211677f462f0817100b1ca6c281/AGENTS.md), blob `4b131cf001fef3dd6f312ab87f2901bf6dabfd53`, links to the governing documents and entry points. The accompanying GCC/Conda direction supplies the setup protocol for the Linux verification route already in the plan and layout.

The [combined plan and layout review](https://github.com/pchemguy/SQLiteInfoSchema/blob/b4a2127ab6aeae6031b6df0f7fe2e741102d4661/docs/dev/PLAN-REVIEW-REPORT.md), blob `bdb83ce21fe2e4f12371911c9298b5c5717f8111`, records a Ready result. Revision 2 resolves placement of host-side verification utilities and checks the layout against the accepted plan. The Tcl helpers generated the expected guarded dispatcher call from a disposable copy of the template. The review also checked build output ownership, pytest configuration, and local navigation.

The [DOCS-007 acceptance](https://github.com/pchemguy/SQLiteInfoSchema/commit/a1748872f9506152520b138d93f3fbe2d079c01b) was published and its branch, parent, tree, approved layout, guidance, and combined review were verified. GitHub readback confirmed [issue #7](https://github.com/pchemguy/SQLiteInfoSchema/issues/7#issuecomment-7280230801) closed as completed in the documentation milestone.

## Accepted implementation task list

The DOCS-008 [task list](TASKS.md), Git blob `1207f072a93e558383b11182dc8c3e34d3e3f9e6`, assigns 23 delivery tasks, one standalone milestone review, and four phase reviews. Each of the twelve milestones has an exit task and report. T-002 delivers the first working `funcs` query. T-004 covers the Python environment and library checks before pytest runs. It uses the [GCC/Conda protocol at the reviewed revision](https://github.com/pchemguy/SQLite-ICU-MinGW/tree/16992ef590ca2d45bab7224b225fa5c54ada877d/Current/GCC) with a local hook for the Info Schema checkout. The updated [contributor guidance](../../AGENTS.md), blob `9da5ff6b2ba9c544e00f81bcd4eccfe66c9e9e1a`, links to that setup and the task list.

The [task-list conformance review](https://github.com/pchemguy/SQLiteInfoSchema/blob/b4a2127ab6aeae6031b6df0f7fe2e741102d4661/docs/dev/TASKS-REVIEW-REPORT.md), blob `2cfbf193fec7a0819a8c8efbe8a70ea877fc9545`, records a Ready result. It checked the plan and layout, SQL coverage, task dependencies, ownership of reports, and the milestone review threshold. Revision 1 clarifies when phase integration occurs and makes the final two-connection catalog check explicit.

The maintainer replied “ok” on 30 November 2026 to the [published task list and conformance review](https://github.com/pchemguy/SQLiteInfoSchema/commit/bb5b62429e27d5ad9007ba935df141ae9095868c), accepting the proposed task list and authorizing review of the full documentation package. The approved task list, conformance review, and contributor guidance retain the Git blobs identified above.

The [DOCS-008 acceptance](https://github.com/pchemguy/SQLiteInfoSchema/commit/80f6bfc213a381fc36b7c4c0e1beaeb7ef08b73b) was published on `design-docs/main`. Its parent, tree, approved task-list and review blobs, decision record, and initial checkbox transition were verified. GitHub confirmed [issue #8](https://github.com/pchemguy/SQLiteInfoSchema/issues/8#issuecomment-7280657436) closed as completed in the documentation milestone.

## Whole-package review

The [documentation package review](https://github.com/pchemguy/SQLiteInfoSchema/blob/b4a2127ab6aeae6031b6df0f7fe2e741102d4661/docs/dev/DOCS-QC-REPORT.md), Git blob `7834f35a5133bf9c231f5214e98fa82f596c6ea2`, records a passing result. It checked the accepted source and decision history, all nine issue associations, task dependencies, eleven reference queries, sixteen statistics, build staging, and the Linux pytest route. QC-01 aligned the architecture's rescan sentence with the already accepted callback contract. The resulting architecture blob is `2a0d205597954d94a0d725a56aec7e4468b02fd6`. End-to-end shortcut and platform checks remain assigned to the implementation tasks.

## Integration into main

The [published package commit](https://github.com/pchemguy/SQLiteInfoSchema/commit/df136b7509eea75ac3a926d2c07c14016387a7fd) contains the passing review, preparation evidence, refreshed handoff, and initial DOCS-009 checkmark. GitHub confirmed [issue #9](https://github.com/pchemguy/SQLiteInfoSchema/issues/9#issuecomment-7280867340) and the other eight issues closed as completed in `sdd-docs-main`.

The documentation merge brings this package to the default branch. Publication of the verified merge precedes closure of the [documentation milestone](https://github.com/pchemguy/SQLiteInfoSchema/milestone/1). The [handoff](https://github.com/pchemguy/SQLiteInfoSchema/blob/b4a2127ab6aeae6031b6df0f7fe2e741102d4661/docs/dev/HANDOFF.md) retains the implementation range decision and phase tracking prerequisites.
