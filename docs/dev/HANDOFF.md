# Main preparation handoff

The maintainer authorized autodoc and all remaining checkpoints through the initial seven views. The default branch is main. The documentation branch design-docs/main started at c6207d1. Use [preparation evidence](DOCS_PREPARATION.md), [task checkboxes](DOCS_TASKS.md) and [exploratory decisions](EXPLORATORY_NOTES.md) for continuation. Verify the last published commit and its issue closure before advancing. Implementation requires documentation integration and phase tracking readback.

The documentation package passed QC. Publish its explicit merge to main, close milestone 1 and verify phase associations before T-001.

Phase 1 uses phase/1-reflection-inventories from integrated main 83d566a. Preparation milestone 1 closed. Phase label, milestones 2 through 4, and issues 10 through 12 were verified by readback. The first delivery milestone's evidence is in [1.1](reports/phases/1/1.1.md). Continue with T-002 after issue 10 and milestone 2 close.

[Milestone 1.2](reports/phases/1/1.2.md) completes the seven inventories. The fresh-activation autocommit requirement follows the observed ATTACH/DDL rollback behavior. Continue with the cumulative phase review after issue 11 and milestone 3 close.

The [phase report](reports/phases/1/PHASE-REPORT.md) and [implementation report](reports/IMPLEMENTATION-REPORT.md) record final checks for all seven views. The initial release version is 0.1.0. After T-003 publication, verify issue 12 and milestone 4 closure, integrate the phase branch into main and publish the source release. Subsequent queries require a new feature campaign.

## Revision 001_23acea1

The initial phase shipped as v0.1.0. The active [test relocation campaign](reviews/001_23acea1-infoschema-tests/REVISION-PLAN.md) branches from main at 23acea1cdd22f22af0111a2dec94e6f6b5770624 on revision/001_23acea1-infoschema-tests. The requested scope is to move and run the suite under infoschema/tests and integrate the verified result into main.

A-001 completed and the [revision report](reviews/001_23acea1-infoschema-tests/REVISION-REPORT.md) records both successful invocation paths. The verified campaign tip is ready for its return merge into main.

## Revision 002_4cd1778

The [startup naming campaign](reviews/002_4cd1778-startup-names/REVISION-PLAN.md) tracks the requested automatic activation settings on revision/002_4cd1778-startup-names. The integration target is main.

A-001 is complete. The [revision report](reviews/002_4cd1778-startup-names/REVISION-REPORT.md) records regression coverage and desktop verification for return to main.

## Revision 003_59e9600

The [autoactivation variable rename](reviews/003_59e9600-rename-autoactivate-variable/REVISION-PLAN.md) is scoped to the runtime switch, documentation and verification. Its branch is revision/003_59e9600-rename-autoactivate-variable and its integration target is main.

A-001 is complete. The [verification report](reviews/003_59e9600-rename-autoactivate-variable/REVISION-REPORT.md) records the rename, automated checks and desktop results for integration into main.

## Feature 004_e34749d

Campaign 004 completes the reference SQL. Preparation merged at fc5253e and implementation milestone 2.1 closed after commit 0a6fb4c. Issues 22 and 23 track phase 2. The [campaign implementation report](features/004_e34749d-remaining-inventories/IMPLEMENTATION-REPORT.md) records the verified source for release 0.2.0. The [main task list](TASKS.md) owns the incorporated tasks; the campaign package retains the historical preparation records.

## Revision 005_3d8fd37

The [SQL surface coverage review](reviews/005_3d8fd37-sql-surface-coverage/REVIEW-REPORT.md) covers all 18 inventories. The [revision report](reviews/005_3d8fd37-sql-surface-coverage/REVISION-REPORT.md) records A-001, both pytest runs, mutation checks and the open TEMP-shadowing defect. The campaign returns test and review changes to main.

## Revision 006_8370820

Revision 006 corrects the TEMP-shadowing defect recorded in [issue 24](https://github.com/pchemguy/SQLiteInfoSchema/issues/24). The [revision report](reviews/006_8370820-main-pragma-lookups/REVISION-REPORT.md) records both full-suite runs and the standalone reference SQL check.

## Revision 007_adb8131

The [README](../../README.md) now contains the SQL reference, activation and client guidance, harness integration, architecture and C source guide. The [revision report](reviews/007_adb8131-readme/REVISION-REPORT.md) records the verified examples and both test runs.

A-002 extends revision 007 after its initial merge at c745318. The DB Browser section includes the 3.13.1 GUI detach crash, a verified SQL workaround, and the maintainer's check with nightly 3.13.99.

A-003 documents the Browse Data crash trigger, SQL workaround and upstream fix for source builds.

## Revision 008_42f189e

The [source comment review](reviews/008_42f189e-source-comments/REVIEW-REPORT.md) covers the descriptor table, cursor callbacks, activation and both entry points. The [revision plan](reviews/008_42f189e-source-comments/REVISION-PLAN.md) tracks the comment-only change on revision/008_42f189e-source-comments, returning to main.

A-001 is complete. The [revision report](reviews/008_42f189e-source-comments/REVISION-REPORT.md) records matching preprocessor output in four configurations and 113 passing tests on each runtime.

## Feature 009_3f2b71b

The [environment inventory campaign](features/009_3f2b71b-environ/FEATURE_PREPARATION.md) starts from main at 3f2b71bca22e04f6a86b6a6a1f80a57bcdf808c8 on `design-docs/009_3f2b71b-environ`. [Preparation tasks](features/009_3f2b71b-environ/FEATURE_DOCS_TASKS.md) track the work. The first checkpoint is approval of the proposed environment module and view brief before dependent design.

The approved environment brief and its design, specification, delivery and task records are ready for package review. The maintainer directed implementation after the single documentation pass.

The [environment inventory package](features/009_3f2b71b-environ/FEATURE-QC-REPORT.md) passed review. After integration into main, close milestone 8 and verify phase 3 tracking before T-006 on feature/009_3f2b71b-environ.

Preparation merged at [11d04f1](https://github.com/pchemguy/SQLiteInfoSchema/commit/11d04f15189042a22fe3d53bf0d1973bb77daad2). Milestone 8 closed. Phase 3 tracking was verified for [T-006](https://github.com/pchemguy/SQLiteInfoSchema/issues/35) and [T-007](https://github.com/pchemguy/SQLiteInfoSchema/issues/36) before implementation. [Milestone 3.1](features/009_3f2b71b-environ/3.1.md) records the native cursor and SQL checks. T-007 covers cumulative review and incorporation.

T-006 was published at [81301bd](https://github.com/pchemguy/SQLiteInfoSchema/commit/81301bd0869224381e61e5e5bbd00137fa69f3b5) and milestone 9 closed. T-007 incorporates the accepted feature documents and [cumulative results](features/009_3f2b71b-environ/PHASE-REPORT.md). The [implementation report](features/009_3f2b71b-environ/IMPLEMENTATION-REPORT.md) describes the release inputs and native platform limits. After publication, close milestone 10, integrate the feature and verify the 0.4.0 source release on main.

## Revision 010_3700c2f

Campaign 009 merged at [916aff4](https://github.com/pchemguy/SQLiteInfoSchema/commit/916aff4512d2df876d3f1d5d30eeb7401b9d9247) and [0.4.0](https://github.com/pchemguy/SQLiteInfoSchema/releases/tag/v0.4.0) shipped. The [README revision](reviews/010_3700c2f-readme/REVISION-PLAN.md) covers released behavior and the subsequent Windows harness changes on `revision/010_3700c2f-readme`, targeting `main`. The maintainer preapproved focused documentation changes within the existing structure.

[Revision 010 results](reviews/010_3700c2f-readme/REVISION-REPORT.md) cover the README examples, view reference, access warning and differences between the release and the current build scripts. A-001 passed verification for integration into `main`. No structural or runtime changes are pending.

## Feature 011_a05e84f

Revision 010 integrated at [50c2a9e](https://github.com/pchemguy/SQLiteInfoSchema/commit/50c2a9e2e78be4c9e45244cf1bd0d52ab4866976). The [binary path campaign](features/011_a05e84f-sqlite-path/FEATURE_PREPARATION.md) starts at [a05e84f](https://github.com/pchemguy/SQLiteInfoSchema/commit/a05e84f45e3698f84db48eae2edbba8df6933396) on `design-docs/011_a05e84f-sqlite-path`, targeting `main`. [Preparation tasks](features/011_a05e84f-sqlite-path/FEATURE_DOCS_TASKS.md) track the stages. The first checkpoint is the maintainer's review of the feature brief.

[FDOCS-001](https://github.com/pchemguy/SQLiteInfoSchema/commit/88b7387aff1cdb5a58c55a52b3f4ab55a4be74eb) is published and issue #37 is closed. The [feature brief](features/011_a05e84f-sqlite-path/FEATURE.md) awaits review of registration timing and unavailable-path behavior. Resume at [FDOCS-002](https://github.com/pchemguy/SQLiteInfoSchema/issues/38) before dependent design.

The maintainer approved the [binary path brief](features/011_a05e84f-sqlite-path/FEATURE.md) and requested autodoc followed by implementation. Keep the loader spelling and omit the Linux executable fallback. [Preparation](features/011_a05e84f-sqlite-path/FEATURE_PREPARATION.md) records this decision.

The [task list](features/011_a05e84f-sqlite-path/FEATURE-TASKS.md) completes the approved documentation pass. The maintainer explicitly requested implementation afterward. Review the package before publishing preparation to main and activating phase 4.

The [preparation package](features/011_a05e84f-sqlite-path/FEATURE-QC-REPORT.md) passed review. Publish the preparation merge, close milestone 11 and verify phase 4 tracking before implementing T-008.

Preparation integrated at [2ab1ce5](https://github.com/pchemguy/SQLiteInfoSchema/commit/2ab1ce52139642b7ceac3435bdeca78fc12dc049). Milestone 11 closed. The phase 4 label, milestones 12 and 13 and issues [46](https://github.com/pchemguy/SQLiteInfoSchema/issues/46) and [47](https://github.com/pchemguy/SQLiteInfoSchema/issues/47) were verified before implementation on `feature/011_a05e84f-sqlite-path`. [Milestone 4.1](features/011_a05e84f-sqlite-path/4.1.md) records the implementation and checks. T-009 owns cumulative review and incorporation.

T-008 was published at [8f32ce6](https://github.com/pchemguy/SQLiteInfoSchema/commit/8f32ce6898fa8c2dcaaf305f17b2b31c5dbaf608) and milestone 12 closed. T-009 incorporates the approved contract and records the [desktop checks](features/011_a05e84f-sqlite-path/4.2.md), [phase review](features/011_a05e84f-sqlite-path/PHASE-REPORT.md) and [release inputs](features/011_a05e84f-sqlite-path/IMPLEMENTATION-REPORT.md). After publishing this checkpoint, verify closure of issue 47 and milestone 13, integrate phase 4 into main and publish the 0.5.0 source release.

## Revision 012_7cfb2c2

Phase 4 merged at [0a5154a](https://github.com/pchemguy/SQLiteInfoSchema/commit/0a5154a6b65dfc738e182eeb6063b03f7cf0c5d6) and [0.5.0](https://github.com/pchemguy/SQLiteInfoSchema/releases/tag/v0.5.0) shipped. The maintainer approved R01–R10 for a [focused README revision](reviews/012_7cfb2c2-readme/REVISION-PLAN.md) on `revision/012_7cfb2c2-readme` from [main, 7cfb2c2](https://github.com/pchemguy/SQLiteInfoSchema/commit/7cfb2c2d498113a5e61351403ca864370c6de2f2). Return to `main` after verification. Keep the current composition and leave code and external harness changes separate.

[Revision 012 verification](reviews/012_7cfb2c2-readme/REVISION-REPORT.md) covers all ten accepted README findings. A-001 passed the Linux build and example checks for integration into `main`. The external GCC hook and support for manual-only builds in the full pytest suite remain separate work.

## Revision 013_57cce56

[Revision 012](reviews/012_7cfb2c2-readme/REVISION-REPORT.md) merged into main at [57cce56](https://github.com/pchemguy/SQLiteInfoSchema/commit/57cce5668a76bdc2e11839831b4507aed4e49a00). After [GCC PR 38](https://github.com/pchemguy/SQLite-ICU-MinGW/pull/38) merged, the maintainer's [pytest compatibility revision](reviews/013_57cce56-pytest-activation/REVISION-PLAN.md) started from that Info Schema baseline on `revision/013_57cce56-pytest-activation`. The target is `main`. Keep the runtime and version unchanged.

[Revision 013 results](reviews/013_57cce56-pytest-activation/REVISION-REPORT.md) complete A-001. All eight Linux combinations passed. The test suite now detects clean startup separately from optional functionality and accepts explicit expectations for both. Return the verified revision to `main` without a runtime or version change.

## Revision 014_110e99d

Revision 013 integrated at [2709199](https://github.com/pchemguy/SQLiteInfoSchema/commit/2709199f43d4100ead74f73900f6aa941133ee4f). The [Python path revision](reviews/014_110e99d-python-sqlite-path/REVISION-PLAN.md) starts on `revision/014_110e99d-python-sqlite-path` at [main, 110e99d](https://github.com/pchemguy/SQLiteInfoSchema/commit/110e99d5653ed5b4a215251865d51b83b980ca62). Verify the expected library relative to the interpreter for Conda and standalone installations, then return to `main`.

[Revision 014 results](reviews/014_110e99d-python-sqlite-path/REVISION-REPORT.md) complete A-001. The expected file now comes from the Python installation. All eight Linux configurations and the standalone interpreter checks passed. Windows checks used extracted package files. Integrate into `main` without a runtime or release change.

## Revision 015_7176345

Revision 014 integrated at [7176345](https://github.com/pchemguy/SQLiteInfoSchema/commit/71763459ffca1edb3c9274bc52b126b8ac91a174). The [autoextension registry revision](reviews/015_7176345-autoextension-registry/REVISION-PLAN.md) is open on `revision/015_7176345-autoextension-registry` from that commit on `main`. Resume with A-001 when the maintainer supplies the registry instructions. No implementation has started.

The maintainer supplied the [registry requirements](reviews/015_7176345-autoextension-registry/REVISION-PLAN.md#a-001--expose-the-configured-autoextensions). Revision 015 now includes the dispatcher's source ordering from [c84c13f](https://github.com/pchemguy/SQLiteInfoSchema/commit/c84c13fbb4f92e55e134b74e441d54c7621a0d63). Execute the generator and view change together under A-001.

[Revision 015 results](reviews/015_7176345-autoextension-registry/REVISION-REPORT.md) complete A-001. The dispatcher supplies `SQLITE_AUTOEXT_LIST` and the optional `autoexts(name)` view exposes it. All eight Linux configurations and both desktop checks passed. Return the revision to `main` with the existing version unchanged.

## Revision 016_c3a40f8

Revision 015 integrated at [c3a40f8](https://github.com/pchemguy/SQLiteInfoSchema/commit/c3a40f88f3bf613c8946ed6f8651f53a218d0661). The [built-in registry revision](reviews/016_c3a40f8-builtin-autoexts/REVISION-PLAN.md) starts there on `revision/016_c3a40f8-builtin-autoexts`. Extend the list and use SQLite's trailing-comma support while preserving the existing initialization sequence.

[Revision 016 verification](reviews/016_c3a40f8-builtin-autoexts/REVISION-REPORT.md) completes A-001. The generator supplies dispatcher entries without array brackets. Info Schema adds the built-ins and brackets in `IS_AUTOEXT_JSON`. All eight Linux suite configurations passed. Return the verified change to `main` with the version unchanged.

## Revision 017_0b8d1fe

Revision 016 integrated at [ad7b28b](https://github.com/pchemguy/SQLiteInfoSchema/commit/ad7b28b8c166e6c5b9b69f5275cc5180dc659e6f). The [README revision](reviews/017_0b8d1fe-readme/REVISION-PLAN.md) starts after PR #48 on `revision/017_0b8d1fe-readme`. Complete A-001, integrate into main and publish 0.6.0 from the verified release commit.

[Revision 017 verification](reviews/017_0b8d1fe-readme/REVISION-REPORT.md) completes R01–R15 under A-001. All eight Linux suite configurations and four supplemental checks passed. Return to `main` for the authorized 0.6.0 release. Verify VERSION, release notes, the tag target and both source distribution assets.

## Revision 018_251e564

Revision 017 integrated at [c6f950d](https://github.com/pchemguy/SQLiteInfoSchema/commit/c6f950d6a4632356dfc96c87ef1e03e87b5e42ca). The [R08 follow-up](reviews/018_251e564-pytest-autoexts/REVISION-PLAN.md) starts from the published 0.6.0 commit on `revision/018_251e564-pytest-autoexts`. Complete A-001 and return the test and README changes to main without a release.

[Revision 018 verification](reviews/018_251e564-pytest-autoexts/REVISION-REPORT.md) completes A-001. Pytest now rejects a missing registry, a missing Info Schema entry and an unexpected registry on the standard loadable route. All twelve unmodified Linux configuration runs passed. Integrate into `main` without changing the release.
