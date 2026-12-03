# Feature preparation record

## Identity and request

- Campaign `016_3d8d587` starts from `3d8d587c23bc22f7422055518fcc09ace98025f1` on `main`.
- Preparation branch `design-docs/016_3d8d587-module-inventory-instance` targets `main`. The intended implementation branch is `feature/016_3d8d587-module-inventory-instance`, based on the published preparation result.
- The maintainer requested a feature campaign for a named module inventory instance using the existing `pragma_schema` registration. The public companion view must work under both trust settings. The maintainer directed that `_modules` expose the unfiltered registry.
- Governing baseline: [PROJECT](PROJECT.md), [SPEC](SPEC.md), and [architecture](ARCHITECTURE.md). The current companion view reads `is__modules`, which filters the `is__*` names.

## Current control

- Interactive, one pass. Brief approval is the first human checkpoint. The current request covers opening the campaign. The [feature brief](FEATURE.md) is pending approval.
- GitHub tracking is enabled. [Preparation milestone #32](https://github.com/pchemguy/SQLiteInfoSchema/milestone/32) and all nine FDOCS issue associations were verified before repository changes.

| Stage | Issue | Evidence |
| --- | --- | --- |
| FDOCS-001 | [#119](https://github.com/pchemguy/SQLiteInfoSchema/issues/119) | Baseline, branch, scope and tracking verified. Existing project provenance reused. Opening commit `709a6e9ffed5d6df2833ccc60a579631022e6db3` published and issue closure verified. |
| FDOCS-002 | [#118](https://github.com/pchemguy/SQLiteInfoSchema/issues/118) | Brief revised to require the full native registry from `_modules`, including `is__*` names. The filter in the public view remains a separate proposal for brief review. |
| FDOCS-003 | [#120](https://github.com/pchemguy/SQLiteInfoSchema/issues/120) | Pending. |
| FDOCS-004 | [#122](https://github.com/pchemguy/SQLiteInfoSchema/issues/122) | Pending. |
| FDOCS-005 | [#121](https://github.com/pchemguy/SQLiteInfoSchema/issues/121) | Pending. |
| FDOCS-006 | [#123](https://github.com/pchemguy/SQLiteInfoSchema/issues/123) | Pending. |
| FDOCS-007 | [#124](https://github.com/pchemguy/SQLiteInfoSchema/issues/124) | Pending. |
| FDOCS-008 | [#125](https://github.com/pchemguy/SQLiteInfoSchema/issues/125) | Pending. |
| FDOCS-009 | [#126](https://github.com/pchemguy/SQLiteInfoSchema/issues/126) | Pending. |
