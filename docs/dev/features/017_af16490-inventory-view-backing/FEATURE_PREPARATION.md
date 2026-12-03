# Feature preparation record

## Identity and request

- Campaign `017_af16490` starts from `af1649062ff9587849f5effa3655ec89c054fbaf` on `main`.
- Preparation branch `design-docs/017_af16490-inventory-view-backing` targets `main`. The intended implementation branch is `feature/017_af16490-inventory-view-backing`, based on the published preparation result.
- The maintainer requested a feature campaign for migrating the companion `collations`, `compile_options`, `functions`, and `pragmas` views in the same fashion as `modules`.
- Governing baseline: [PROJECT](../../PROJECT.md), [SPEC](../../SPEC.md), [architecture](../../ARCHITECTURE.md), and the [v0.13.0 module inventory feature](../016_3d8d587-module-inventory-instance/README.md).

## Current control

- Autodoc, one pass. The maintainer approved the brief and directed implementation after preparation. Proceed through package QC and Phase 12 activation after the pass.
- GitHub tracking is enabled. [Preparation milestone #35](https://github.com/pchemguy/SQLiteInfoSchema/milestone/35) and all nine FDOCS issue associations were verified before repository changes.

| Stage | Issue | Evidence |
| --- | --- | --- |
| FDOCS-001 | [#130](https://github.com/pchemguy/SQLiteInfoSchema/issues/130) | Baseline, branch, scope and tracking verified. Existing project provenance reused. Opening commit `8f70b11bc97db8fb3787b0b187a80b91a30624f0` published and issue closure verified. |
| FDOCS-002 | [#132](https://github.com/pchemguy/SQLiteInfoSchema/issues/132) | The maintainer approved the brief at 42bd573e47ab5136d55d28d20e0d0dd6fdd62fa1, selected autodoc and directed implementation after preparation. |
| FDOCS-003 | [#131](https://github.com/pchemguy/SQLiteInfoSchema/issues/131) | Reuse ARCHITECTURE at the main baseline. One registration selects a per-instance declaration. Activation owns the companion schema and native scans remain within the virtual table. |
| FDOCS-004 | [#135](https://github.com/pchemguy/SQLiteInfoSchema/issues/135) | Reuse the shared module callbacks and cursor lifecycle. The feature decomposition describes how native compile option rows map to the existing public pairs. |
| FDOCS-005 | [#134](https://github.com/pchemguy/SQLiteInfoSchema/issues/134) | The feature specification covers creation, exact public columns and order, compile-option values, trust, and stable module registration. Accepted through autodoc. |
| FDOCS-006 | [#133](https://github.com/pchemguy/SQLiteInfoSchema/issues/133) | One delivery milestone and one phase review milestone cover native instances, view activation and the release. |
| FDOCS-007 | [#138](https://github.com/pchemguy/SQLiteInfoSchema/issues/138) | Reuse layout.md at the main baseline. src/infoschema.c owns declarations, native scans and activation. Existing pytest suites, README and the feature evidence directory cover verification and documentation. |
| FDOCS-008 | [#137](https://github.com/pchemguy/SQLiteInfoSchema/issues/137) | FEATURE-TASKS assigns T-050 through T-052 once and records the ordering of delivery and review. |
| FDOCS-009 | [#136](https://github.com/pchemguy/SQLiteInfoSchema/issues/136) | The whole package passed review against the accepted brief and main baseline. Phase activation follows publication and preparation milestone closure. |
