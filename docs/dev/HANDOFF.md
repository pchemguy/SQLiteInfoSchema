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

Campaign 029 delivers live `hide_system` updates and helper-backed catalog statistics. All schema-aware public views use `main`. The [implementation report](features/029_68a8f23-live-hide-system/IMPLEMENTATION-REPORT.md) and [feature archive](features/029_68a8f23-live-hide-system/README.md) record verification and integration evidence.

## Active revision 030

The [revision plan](reviews/030_c0f54a1-remove-hide-system/REVISION-PLAN.md) covers the reported crash, removal of `hide_system`, and restoration of the fixed system-object filter. Branch `revision/030_c0f54a1-remove-hide-system` starts from `main` at `c0f54a1c1e5cfe07f3d6707bb360ee4296cfc129` and targets `main`.

The maintainer approved implementation. V-001 is complete. See the [baseline results](reviews/030_c0f54a1-remove-hide-system/REVISION-REPORT.md).
