# Feature preparation record

## Identity and request

- Campaign `031_7f9b494` starts from `7f9b49455d7f2bde0fec7f8f96c2d3988d646ea0` on `main`.
- Preparation branch `design-docs/031_7f9b494-companion-config` targets `main`. The intended implementation branch is `feature/031_7f9b494-companion-config`, from the published preparation.
- The maintainer requested a companion `"~config"` table with integer `hide_system` values and a primary-key conflict rule so plain `INSERT` can set or replace the property.
- Main baseline owners are the [architecture](../../ARCHITECTURE.md), [decomposition](../../DECOMPOSITION.md), [specification](../../SPEC.md), [delivery plan](../../PLAN.md), and [tasks](../../TASKS.md). The [feature documentation checklist](FEATURE_DOCS_TASKS.md) owns preparation checkoffs.

## Current control

- The maintainer approved the component design and authorized the remaining single-pass preparation, package QC, and implementation within the accepted companion configuration scope. Remaining document checkpoints use that preapproval. Delivery uses the existing strict scope policy.
- Tracking is enabled. Verified [milestone 54 and nine stage issues](https://github.com/pchemguy/SQLiteInfoSchema/milestone/54) against campaign and task markers, exact membership and milestone associations before branch setup.
- The maintainer approved the [feature brief](FEATURE.md). The [component design](FEATURE_DECOMPOSITION.md) is accepted.

## Decisions and applicability

- The accepted design direction uses integer `0` to include system objects and integer `1` to hide them. A missing property preserves the existing hidden default. The property is local to the activated companion, with normal SQL transaction behavior.
- The brief is to preserve `isa()`'s current arities and activation behavior and use the companion's filtered helpers as the source for matching statistics.

## Stage evidence

| Stage | Source and evidence |
| --- | --- |
| FDOCS-001 | Verified the published `main` baseline, preparation ownership, and tracking projection. Reused the initialized [manual provenance directory](../../../ai-logs/AGENTS.md). |
| FDOCS-002 | The maintainer approved [FEATURE.md](FEATURE.md) at proposal commit `19fea07` (blob `1ce0ded03bfdf626e10ac40763966f66b9816894`). |
| FDOCS-003 | Reuse [ARCHITECTURE.md](../../ARCHITECTURE.md) at blob `30bb8816f64f4145a0eb9c661d5697c719a273dc` for component boundaries and connection lifecycle. The companion already provides writable storage and local helpers. The change is confined to companion setup and the existing catalog scans, with the current stats composition. |
| FDOCS-004 | The maintainer approved [FEATURE_DECOMPOSITION.md](FEATURE_DECOMPOSITION.md) at `21370d1` (blob `5ccf25d7898ebed702cbb9f37d3da4b40ba00dc7`). It owns the inline configuration schema and the helper association and scan design. A SQL probe verified alias qualification, both trust settings, plain INSERT replacement, and rollback using a custom companion and a conflicting config table in the target schema. The probe exercised the proposed SQL pattern over the existing full catalog provider. |
| FDOCS-005 | [Feature specification](FEATURE-SPEC.md) blob `0ec8b1618e6aad8df867c31d131d00ce601db358` passed [contract review](FEATURE-SPEC-REVIEW-REPORT.md) and is accepted under the maintainer’s authorization to proceed through implementation. |
| FDOCS-006 | [Feature plan](FEATURE-PLAN.md) blob `667d50b36ac361e8bf4e4c8059887ede35c467d3` covers one delivered phase with the companion filter and its review. [Plan and layout review](FEATURE-PLAN-REVIEW-REPORT.md) is Ready. |
| FDOCS-007 | Reused [layout.md](../../layout.md) at blob `16cd213ebd8525cced8dbeb40c0a314140ca8adf`. The placement review in [FEATURE-PLAN-REVIEW-REPORT.md](FEATURE-PLAN-REVIEW-REPORT.md) confirms the existing source, test, and documentation paths. |
| FDOCS-008 | [Feature tasks](FEATURE-TASKS.md) blob `713fd2785a4eb726fdb0f980017101fe4a041ef3` has one executable owner per deliverable and passed [task review](FEATURE-TASKS-REVIEW-REPORT.md). |
| FDOCS-009 | The [package review](FEATURE-QC-REPORT.md) passed for published review input `9001d2c`. Integration and milestone closure are pending. |

## Pending transitions

Preparation was integrated into main in `1ad8bf7` and milestone 54 closed. The feature phase and incorporation evidence are in the [phase review](PHASE-REPORT.md).
