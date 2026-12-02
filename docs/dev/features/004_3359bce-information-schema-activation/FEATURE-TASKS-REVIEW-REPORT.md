# Review of the Phase 8 implementation tasks

## Current gate

**Task list ready for final package review.** Reviewed [FEATURE-TASKS.md](FEATURE-TASKS.md), blob `8121d2aca14752bf03b0b6dc753f016f48a86756`, against the [plan and layout](FEATURE-PLAN.md) (`3a15c4deafe57c50ab0a7cb1c4698114bc652a6f`) and the [specification](FEATURE-SPEC.md) (`15aeb378731e35af8687acf6affaf160850b8343`). The [plan review](FEATURE-PLAN-REVIEW-REPORT.md) and [specification review](FEATURE-SPEC-REVIEW-REPORT.md) identify their governing inputs and evidence.

| Boundary | Executable scope |
| --- | --- |
| 8.1 — Activate and configure the information schema | Two delivery tasks. T-038 owns the manual SQL entry point and the state machine, including the native source, safe detachment and failure/cleanup behavior. T-039 owns both startup controls, changed inventory and fixture behavior, the runnable examples and complete milestone review. These tasks have independent observable outcomes and share the same activation routine. |
| 8.2 — Phase review | One dedicated review after closure of 8.1. T-040 owns regression and native build evidence, current documentation, archive and publishing from the verified integration. |

Parsed the four-space hierarchy and checked unique T-038 through T-040, the two milestone names, and each predecessor. The [main checklist](../../TASKS.md), blob `2775587f5f1f77c7f87e7b908c4455e5fc7a13b5`, contains checked T-001 through T-037 in order. All new tasks are open. Cross-checked the specification’s four acceptance groups, tracked activation gate, report owners, both pytest roots, and fixed release asset contract. No task-list findings remain.
