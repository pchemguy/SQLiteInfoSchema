# Feature preparation record

## Identity and request

- Campaign `016_3d8d587` starts from `3d8d587c23bc22f7422055518fcc09ace98025f1` on `main`.
- Preparation branch `design-docs/016_3d8d587-module-inventory-instance` targets `main`. The intended implementation branch is `feature/016_3d8d587-module-inventory-instance`, based on the published preparation result.
- The maintainer requested a feature campaign for a named module inventory instance using the existing `pragma_schema` registration. The public companion view must work under both trust settings. The maintainer directed that `_modules` expose the unfiltered registry.
- Governing baseline: [PROJECT](../../PROJECT.md), [SPEC](../../SPEC.md), and [architecture](../../ARCHITECTURE.md). The current companion view reads `is__modules`, which filters the `is__*` names.

## Current control

- Autodoc, one pass. The maintainer approved the brief and directed implementation after the pass. This covers the subsequent document checkpoints, package QC and Phase 11 implementation.
- GitHub tracking is enabled. [Preparation milestone #32](https://github.com/pchemguy/SQLiteInfoSchema/milestone/32) and all nine FDOCS issue associations were verified before repository changes.

| Stage | Issue | Evidence |
| --- | --- | --- |
| FDOCS-001 | [#119](https://github.com/pchemguy/SQLiteInfoSchema/issues/119) | Baseline, branch, scope and tracking verified. Existing project provenance reused. Opening commit `709a6e9ffed5d6df2833ccc60a579631022e6db3` published and issue closure verified. |
| FDOCS-002 | [#118](https://github.com/pchemguy/SQLiteInfoSchema/issues/118) | Maintainer approved the revised FEATURE proposal at 3ad30d4e533478e6b0602c2a8d7f4fdf4f4ccef7 and selected autodoc followed by implementation. The brief keeps the public view’s prefix, order and existing filter. The backing instance exposes every native module name. |
| FDOCS-003 | [#120](https://github.com/pchemguy/SQLiteInfoSchema/issues/120) | Reused ARCHITECTURE at the main baseline. Registration remains in infoschemaInit and both backing objects use one module registration. The layer boundary stays the same: activation creates schema objects and the virtual-table implementation reads connection metadata. |
| FDOCS-004 | [#122](https://github.com/pchemguy/SQLiteInfoSchema/issues/122) | Reused the scan and cursor API in DECOMPOSITION at the main baseline. FEATURE_DECOMPOSITION selects the instance definition before the shared constructor, separates catalog and native inventory scans, and preserves cleanup and trust marking. |
| FDOCS-005 | [#121](https://github.com/pchemguy/SQLiteInfoSchema/issues/121) | FEATURE-SPEC and adjacent QC cover independent declarations, inventory scope, defaults and rejections, trust settings, isolation, activation and compatibility. Accepted through the selected autodoc mode. |
| FDOCS-006 | [#123](https://github.com/pchemguy/SQLiteInfoSchema/issues/123) | FEATURE-PLAN identifies one phase with a delivery milestone and a single-task phase review milestone. Release preparation uses the established default-branch source-and-checksum flow. |
| FDOCS-007 | [#124](https://github.com/pchemguy/SQLiteInfoSchema/issues/124) | Reused layout.md from the main baseline. src/infoschema.c owns declarations, scanning and activation; infoschema/tests owns SQL regression checks; README.md owns usage. FEATURE-PLAN review applies this allocation. |
| FDOCS-008 | [#125](https://github.com/pchemguy/SQLiteInfoSchema/issues/125) | FEATURE-TASKS and adjacent QC assign T-047 through T-049 once, preserve phase dependencies, and include a final phase review. The requested implementation covers the whole phase. |
| FDOCS-009 | [#126](https://github.com/pchemguy/SQLiteInfoSchema/issues/126) | Whole-package QC found the accepted brief, scoped design, SPEC, Phase 11 plan, existing layout, and unique T-047 through T-049 consistent. The implementation phase is eligible after publication, preparation milestone closure and phase tracking readback. |

## Scope correction before implementation

The maintainer directed that the public `modules` view also expose the unfiltered registry. This supersedes the earlier compatibility proposal to preserve the `is__*` exclusion. The named `_modules` instance and public view now return the same complete registry. Autodoc remains selected and the revised feature documents govern Phase 11.
