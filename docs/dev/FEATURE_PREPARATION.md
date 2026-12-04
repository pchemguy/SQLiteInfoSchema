# Feature preparation record

## Identity and request

- Campaign `031_7f9b494` starts from `7f9b49455d7f2bde0fec7f8f96c2d3988d646ea0` on `main`.
- Preparation branch `design-docs/031_7f9b494-companion-config` targets `main`. The intended implementation branch is `feature/031_7f9b494-companion-config`, from the published preparation.
- The maintainer requested a companion `"~config"` table with integer `hide_system` values and a primary-key conflict rule so plain `INSERT` can set or replace the property.
- Main baseline owners are the [architecture](ARCHITECTURE.md), [decomposition](DECOMPOSITION.md), [specification](SPEC.md), [delivery plan](PLAN.md), and [tasks](TASKS.md). The [feature documentation checklist](FEATURE_DOCS_TASKS.md) owns preparation checkoffs.

## Current control

- Interactive single-pass preparation covers the companion configuration and system-object filter. Delivery uses the existing strict scope policy.
- Tracking is enabled. Verified [milestone 54 and nine stage issues](https://github.com/pchemguy/SQLiteInfoSchema/milestone/54) against campaign and task markers, exact membership and milestone associations before branch setup.
- The maintainer approved the first [feature brief](FEATURE.md). Next is the architecture assessment.

## Decisions and applicability

- The accepted design direction uses integer `0` to include system objects and integer `1` to hide them. A missing property preserves the existing hidden default. The property is local to the activated companion, with normal SQL transaction behavior.
- The brief is to preserve `isa()`'s current arities and activation behavior and use the companion's filtered helpers as the source for matching statistics.

## Stage evidence

| Stage | Source and evidence |
| --- | --- |
| FDOCS-001 | Verified the published `main` baseline, preparation ownership, and tracking projection. Reused the initialized [manual provenance directory](../ai-logs/AGENTS.md). |
| FDOCS-002 | The maintainer approved [FEATURE.md](FEATURE.md) at proposal commit `19fea07` (blob `1ce0ded03bfdf626e10ac40763966f66b9816894`). |

## Pending transitions

[FDOCS-001](https://github.com/pchemguy/SQLiteInfoSchema/issues/210) was published in `10162dc` and its issue closure was verified. Publish the approval checkpoint and verify [FDOCS-002](https://github.com/pchemguy/SQLiteInfoSchema/issues/211) closure before the architecture assessment.
