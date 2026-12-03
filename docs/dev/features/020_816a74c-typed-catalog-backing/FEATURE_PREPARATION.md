# Feature preparation record

## Identity and request

- Campaign `020_816a74c` starts at `816a74c7e2f5642e5ec6f52a68a578bef6f03124` on `main`.
- Preparation branch `design-docs/020_816a74c-typed-catalog-backing` targets `main`. Implementation will use `feature/020_816a74c-typed-catalog-backing` based on the published preparation result.
- The maintainer requested migration of the companion tables, views, indexes, and triggers listings. The helpers must accept a schema name and use `main` for omitted, empty, or SQL NULL arguments.
- Governing sources include [SPEC](../../SPEC.md), [ARCHITECTURE](../../ARCHITECTURE.md), and the [prior migration](../019_0d98ea3-database-inventory-backing/README.md).

## Current control

- Autodoc, one pass, with the default strict scope. The maintainer approved the brief and directed implementation, including package QC and Phase 14.
- [Preparation milestone #41](https://github.com/pchemguy/SQLiteInfoSchema/milestone/41) and all nine issue associations were verified before repository changes.

| Stage | Issue | Evidence |
| --- | --- | --- |
| FDOCS-001 | [#154](https://github.com/pchemguy/SQLiteInfoSchema/issues/154) | Baseline, scope, branch identities, provenance and tracking verified. |
| FDOCS-002 | [#156](https://github.com/pchemguy/SQLiteInfoSchema/issues/156) | The maintainer approved the published brief and selected autodoc and implementation. |
| FDOCS-003 | [#155](https://github.com/pchemguy/SQLiteInfoSchema/issues/155) | Reuse the main architecture for native scans, schema selection, and companion activation. |
| FDOCS-004 | [#157](https://github.com/pchemguy/SQLiteInfoSchema/issues/157) | The feature decomposition allocates SQL declarations, the hidden schema input, planning and cursor work, and activation dependencies. |
| FDOCS-005 | [#158](https://github.com/pchemguy/SQLiteInfoSchema/issues/158) | The SQL contract fixes selectors, helper defaults, column contracts and filters, trust, and error handling. |
| FDOCS-006 | [#160](https://github.com/pchemguy/SQLiteInfoSchema/issues/160) | Phase 14 has a delivery milestone and a final review and release milestone. |
| FDOCS-007 | [#161](https://github.com/pchemguy/SQLiteInfoSchema/issues/161) | Reuse the main layout for the C module, catalog and activation pytest suites, and README. |
| FDOCS-008 | [#159](https://github.com/pchemguy/SQLiteInfoSchema/issues/159) | T-056 through T-058 have distinct deliverables, ordered dependencies, and explicit verification. |
| FDOCS-009 | [#162](https://github.com/pchemguy/SQLiteInfoSchema/issues/162) | Whole-package QC passed for the accepted brief, implementation contract and delivery plan. |
