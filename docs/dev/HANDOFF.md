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

Campaign 030 removes the visibility option and restores fixed filtering for SQLite system tables and indexes. The `isa()` function accepts zero, one, or two arguments, and stats still count the corresponding catalog helpers. The [revision result](reviews/030_c0f54a1-remove-hide-system/REVISION-REPORT.md) records the verified implementation and the Linux crash-reproduction limit.

## Active feature 031

Campaign `031_7f9b494` adds a SQL-controlled system-object filter through the companion's `"~config"` table. Preparation starts from `main` at `7f9b49455d7f2bde0fec7f8f96c2d3988d646ea0` on `design-docs/031_7f9b494-companion-config` and targets `main`. The [preparation record](FEATURE_PREPARATION.md) records the current boundary and verified [GitHub tracking](https://github.com/pchemguy/SQLiteInfoSchema/milestone/54).

The feature brief and component design are approved. The [feature tasks](FEATURE-TASKS.md) passed the [preparation package review](FEATURE-QC-REPORT.md). Implementation is authorized after preparation integration and phase tracking activation.
