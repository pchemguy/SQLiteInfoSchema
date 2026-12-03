# Feature preparation record

## Identity and request

- Campaign `013_4b91683` starts from `4b9168378817658ad286d41f637daa87ccf7b9f5` (v0.11.0) on `design-docs/013_4b91683-single-module-infoschema`. The preparation target and intended implementation parent are `main`. The intended implementation branch is `feature/013_4b91683-single-module-infoschema`.
- The original campaign opened for the single-module overhaul. The user split that work into stages and selected the catalog-only stage for this campaign.
- The accepted main baseline is described by [PROJECT](../../PROJECT.md), [ARCHITECTURE](../../ARCHITECTURE.md), [SPEC](../../SPEC.md), and [the implementation](../../../../src/infoschema.c). This campaign owns the preparation sources on its preparation branch.

## Current control

- Autodoc, one pass for the catalog-only scope. The user's brief approval and explicit autodoc selection authorize FDOCS-002 through FDOCS-008. The later document stages use scoped preapproval and retain technical QC.
- Tracking remains enabled. The nine associated issues were verified under [preparation milestone 29](https://github.com/pchemguy/SQLiteInfoSchema/milestone/29).
- Next checkpoint: Package review passed. Publish the preparation on `main` before Phase 10 activation.

## Decisions and applicability

- User-confirmed scope: register `pragma_schema`, support an optional source schema for the catalog instance, default omitted, NULL, or blank values to `main`, and rebase `main_schema` on `_catalog`.
- `is__*` retirement is deferred until the replacement design is fully implemented. The current stage retains existing registrations and limits the new module to catalog reads.
- The brief interprets `pragma_schema(schema_name)` as the arguments to `USING pragma_schema(...)` when creating a named virtual table instance. The view selects from the instance called `_catalog`.

## Activation design proposal

The user proposed keeping `infoschemaInitActivate` as the coordinator and introducing `infoschemaCreateSchemaSql` alongside `infoschemaCreateViewsSql`. The catalog stage can use the new builder as its entry point while retaining the existing view builder:

- `infoschemaInitActivate` coordinates the existing attachment lifecycle and invokes the schema builder. Keep ownership detection, transaction handling, and failure cleanup on the shared activation path.
- `infoschemaCreateSchemaSql` assembles the companion DDL. It emits the schema-qualified `CREATE VIRTUAL TABLE ... _catalog USING pragma_schema` first, then appends the output of `infoschemaCreateViewsSql`.
- `infoschemaCreateViewsSql` keeps generating the views during migration. The existing ownership-token-bearing `main_schema` definition passed to it selects from `_catalog`. Each view has one definition and one creation path.
- Later stages can move the remaining sources and view definitions into the schema builder and remove `infoschemaCreateViewsSql` once the migration is complete.

This proposal informs the architecture stage after the feature brief review.

## Stage evidence

| Stage | Source and outcome |
| --- | --- |
| FDOCS-001 | Context, task list, and handoff established. Issue #108 was closed and read back. |
| FDOCS-002 | [Catalog-only brief](FEATURE.md), blob `5c093f1d650639bb3ed19ba1787213510790b522`, accepted explicitly in chat. Autodoc selection applies to architecture through implementation tasks for this pass. |
| FDOCS-003 | [Architecture](FEATURE_ARCHITECTURE.md) accepted under autodoc. Checked registration order, same-handle metadata reads, trust settings, the existing owner marker, and the shared activation and cleanup path. |
| FDOCS-004 | [Decomposition](FEATURE_DECOMPOSITION.md) accepted under autodoc. Checked per-instance ownership and cursor lifetime, one declaration, input quoting, and explicit boundaries for both SQL builders. The interface and component model fit in the decomposition. |
| FDOCS-005 | [Specification](FEATURE-SPEC.md) and [review](FEATURE-SPEC-REVIEW-REPORT.md) accepted under autodoc. Source selection, declared columns, error behavior, module inventory effects, and lifecycle acceptance criteria are covered. |
| FDOCS-006 | [Plan](FEATURE-PLAN.md) and [strategy review](FEATURE-PLAN-REVIEW-REPORT.md) accepted under autodoc. Phase 10 follows the live plan's Phase 9. Ordered direct module proof, activation integration, and phase review have separate exits. |
| FDOCS-007 | [Plan layout](FEATURE-PLAN.md#layout) and [combined review](FEATURE-PLAN-REVIEW-REPORT.md#layout-review) accepted under autodoc. The existing single source, dual pytest roots, native check paths, and release distribution are sufficient. |
| FDOCS-008 | [Tasks](FEATURE-TASKS.md) and [task review](FEATURE-TASKS-REVIEW-REPORT.md) accepted under autodoc. T-044–T-046 cover the module, dependent activation path, and phase review. The handoff records the stop before package review. |
| FDOCS-009 | [Package review](FEATURE-QC-REPORT.md) passed for the catalog-only scope. The user authorized implementation and confirmed that `pragma_schema` has no prefix. |
