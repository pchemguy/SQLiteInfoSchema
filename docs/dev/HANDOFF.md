# SQLite Info Schema handoff

The active design package describes the built-in module, metadata providers, and companion lifecycle. PLAN and TASKS give the corresponding construction order. Campaign 023 carries the documentation through the v0.18.1 release.

- [Architecture](ARCHITECTURE.md)
- [Specification](SPEC.md)
- [Delivery plan](PLAN.md) and [implementation tasks](TASKS.md)
- [Current package review](DOCS-QC-REPORT.md)
- [Campaign archive](features/023_b4a2127-current-design-docs/README.md)

The plan and checklist were subsequently corrected to use the SDD Manager delivery and review structure. See the [conformance record](reviews/024_cbb415e-plan-task-conformance/REVISION-REPORT.md).

Campaign 025 adds the native PRAGMA trust matrix and documents its relation to the companion views. See the [revision result](reviews/025_d405553-trusted-schema-pragma-tests/REVISION-REPORT.md).

Campaign 026 groups the declarative SQL definitions in the guarded candidate header inside `infoschema.c`. See the [revision result](reviews/026_faa157c-candidate-infoschema-header/REVISION-REPORT.md).

Campaign 027 renames all twelve companion helper tables to use the fixed `zz__` prefix. The corresponding view SQL, direct queries, tests, and documentation use the new names. The [revision result](reviews/027_cf13937-zz-helper-prefix/REVISION-REPORT.md) records verification and the return to `main`.

Campaign 028 changes the twelve companion helpers to the fixed `~` prefix. Generated SQL and direct callers quote the helper identifiers. The [revision result](reviews/028_bde2cc4-tilde-helper-prefix/REVISION-REPORT.md) records verification and the return to `main`.

## Active feature 029

Feature `029_68a8f23` covers live `hide_system` updates and helper-backed catalog statistics. All schema-aware public views continue to use `main`. The preparation branch `design-docs/029_68a8f23-live-hide-system` starts from `main` at `68a8f23fa88447d11a53b732eed3cf94dabc340b` and targets `main`.

Preparation is integrated at `b52e7e5a8d531b2de97f8b6a1c363e3534619205` and its milestone is closed. Phase 1 runs on `feature/029_68a8f23-live-hide-system` with verified delivery milestone [52](https://github.com/pchemguy/SQLiteInfoSchema/milestone/52) and phase review milestone [53](https://github.com/pchemguy/SQLiteInfoSchema/milestone/53). The [feature tasks](FEATURE-TASKS.md) own implementation progress.

The [delivery milestone review](features/029_68a8f23-live-hide-system/1.1.md) verified the live filter and stats counters. Close the delivery milestone before T-086 phase review.
