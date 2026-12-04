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

## Active revision 027

The [revision plan](reviews/027_cf13937-zz-helper-prefix/REVISION-PLAN.md) covers changing the twelve companion helper names from leading `_` to `zz__`, including the view definitions, tests, and current documentation. The working branch `revision/027_cf13937-zz-helper-prefix` branches from `main` at `cf13937227f86198645217d30a61ede44383dd30` and returns to `main` after verified implementation.

The opening checkpoint stops at the plan. The next step is authorization to implement the revision.
