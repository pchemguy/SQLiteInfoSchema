# Feature preparation record

## Identity and request

- Campaign `017_af16490` starts from `af1649062ff9587849f5effa3655ec89c054fbaf` on `main`.
- Preparation branch `design-docs/017_af16490-inventory-view-backing` targets `main`. The intended implementation branch is `feature/017_af16490-inventory-view-backing`, based on the published preparation result.
- The maintainer requested a feature campaign for migrating the companion `collations`, `compile_options`, `functions`, and `pragmas` views in the same fashion as `modules`.
- Governing baseline: [PROJECT](PROJECT.md), [SPEC](SPEC.md), [architecture](ARCHITECTURE.md), and the [v0.13.0 module inventory feature](features/016_3d8d587-module-inventory-instance/README.md).

## Current control

- Interactive, one pass. Brief approval is the first human checkpoint. The current request covers opening the campaign. The [feature brief](FEATURE.md) is pending approval.
- GitHub tracking is enabled. [Preparation milestone #35](https://github.com/pchemguy/SQLiteInfoSchema/milestone/35) and all nine FDOCS issue associations were verified before repository changes.

| Stage | Issue | Evidence |
| --- | --- | --- |
| FDOCS-001 | [#130](https://github.com/pchemguy/SQLiteInfoSchema/issues/130) | Baseline, branch, scope and tracking verified. Existing project provenance reused. Opening commit `8f70b11bc97db8fb3787b0b187a80b91a30624f0` published and issue closure verified. |
| FDOCS-002 | [#132](https://github.com/pchemguy/SQLiteInfoSchema/issues/132) | Brief published for first review. It proposes four local backing instances and preserves the existing public result contracts. |
| FDOCS-003 | [#131](https://github.com/pchemguy/SQLiteInfoSchema/issues/131) | Pending. |
| FDOCS-004 | [#135](https://github.com/pchemguy/SQLiteInfoSchema/issues/135) | Pending. |
| FDOCS-005 | [#134](https://github.com/pchemguy/SQLiteInfoSchema/issues/134) | Pending. |
| FDOCS-006 | [#133](https://github.com/pchemguy/SQLiteInfoSchema/issues/133) | Pending. |
| FDOCS-007 | [#138](https://github.com/pchemguy/SQLiteInfoSchema/issues/138) | Pending. |
| FDOCS-008 | [#137](https://github.com/pchemguy/SQLiteInfoSchema/issues/137) | Pending. |
| FDOCS-009 | [#136](https://github.com/pchemguy/SQLiteInfoSchema/issues/136) | Pending. |
