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

## Active revision 028

The [revision plan](reviews/028_bde2cc4-tilde-helper-prefix/REVISION-PLAN.md) changes the fixed helper prefix to `~` and covers identifier quoting, existing callers, and regression tests. The working branch `revision/028_bde2cc4-tilde-helper-prefix` branches from `main` at `bde2cc4aeeced2ecab23cf7c3f4da655f85f3b84` and targets `main`.

The opening checkpoint stops at the plan, pending implementation authorization.
