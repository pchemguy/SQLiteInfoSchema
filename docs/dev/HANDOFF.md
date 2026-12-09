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

Remaining canonical inventories are in preparation. See FEATURE_PREPARATION.md and FEATURE_DOCS_TASKS.md for the authorized range, tracking and stage evidence.

The autodoc pass completed through FEATURE-TASKS. Package QC and implementation are preapproved.

Package QC passed. Integrate preparation, close milestone 5, and verify phase 2 tracking before T-004.

Preparation merged into main at fc5253e. Phase 2 tracking was verified against issues 22 and 23 and milestones 6 and 7. T-004 implements the eleven remaining inventories. See the [milestone report](reports/phases/2/2.1.md). T-005 owns cumulative verification and incorporation.
