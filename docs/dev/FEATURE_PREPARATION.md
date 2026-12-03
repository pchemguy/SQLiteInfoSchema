# Feature preparation record

## Identity and request

- Campaign `013_4b91683` starts from `4b9168378817658ad286d41f637daa87ccf7b9f5` (v0.11.0) on `design-docs/013_4b91683-single-module-infoschema`. The preparation target and intended implementation parent are `main`. The intended implementation branch is `feature/013_4b91683-single-module-infoschema`.
- The original campaign opened for the single-module overhaul. The user split that work into stages and selected the catalog-only stage for this campaign.
- The accepted main baseline is described by [PROJECT](PROJECT.md), [ARCHITECTURE](ARCHITECTURE.md), [SPEC](SPEC.md), and [the implementation](../../src/infoschema.c). This campaign owns the preparation sources on its preparation branch.

## Current control

- Interactive, one-pass preparation. The revised brief is the current review checkpoint.
- Tracking remains enabled. The nine associated issues were verified under [preparation milestone 29](https://github.com/pchemguy/SQLiteInfoSchema/milestone/29).
- This update ends at brief review. Architecture, specification, and implementation are pending.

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
| FDOCS-002 | [Revised brief](FEATURE.md) incorporates the catalog-only scope. Brief review is pending. See [issue #107](https://github.com/pchemguy/SQLiteInfoSchema/issues/107). |
| FDOCS-003–009 | Pending. |
