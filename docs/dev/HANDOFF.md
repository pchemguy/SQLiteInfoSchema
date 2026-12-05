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

Campaign 031 adds numeric SQL configuration for the companion's system-object filter. A plain insert into `"~config"` sets or replaces `hide_system`, and stats count the filtered helper rows. The [feature archive](features/031_7f9b494-companion-config/README.md) records verification and incorporation for return to `main`.

Revision 032 renames the SQL module and eponymous query source to `infoschema_helper`. The [revision report](reviews/032_e42e1bf-infoschema-helper/REVISION-REPORT.md) records the Linux suite and the stored-table migration checks.

Revision 033 names the hidden selector column `schema` in the catalog and stats providers. The [revision report](reviews/033_49a759c-schema-column/REVISION-REPORT.md) records the tests and stored SQL migration.

Campaign 034 delivers table and view metadata through the companion helpers. Both helpers share six visible columns and use the companion configuration for system names. The [feature archive](features/034_d242f29-table-view-metadata/README.md) records accepted design and [phase verification](features/034_d242f29-table-view-metadata/PHASE-REPORT.md). The verified phase shipped in [v0.21.0](https://github.com/pchemguy/SQLiteInfoSchema/releases/tag/v0.21.0).

Campaign 035 delivers the companion `"~table_xinfo"(schema, table)` helper with native column metadata. See the [feature archive](features/035_7cc4ba4-table-xinfo/README.md) and [phase review](features/035_7cc4ba4-table-xinfo/PHASE-REPORT.md). The phase was integrated at `e1cd346821f0ffd592ce4219ee4d2922b4090970` on `main` with both tracked milestones closed. See the [v0.22.0 release notes](../../RELEASE-NOTES.md).

## Active feature 036

Campaign `036_307b2a2` adds schema-aware table and view column helpers and public views for `main`. Preparation starts from `307b2a2f34acc0516a1620631d3ce9e201e3da45` on `design-docs/036_307b2a2-relation-columns`. See the [preparation record](FEATURE_PREPARATION.md) and [tracking milestone](https://github.com/pchemguy/SQLiteInfoSchema/milestone/63).

Feature 036 preparation checkpoint FDOCS-009. Integrate the preparation on the default branch and verify phase tracking before implementation.

T-093 delivers the two relation column helpers and public views. See the [delivery report](features/036_307b2a2-relation-columns/1.1.md) and [milestone 64](https://github.com/pchemguy/SQLiteInfoSchema/milestone/64). Phase review follows verified tracking closure.
