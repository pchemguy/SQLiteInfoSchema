# Feature preparation record

## Identity and request

- Campaign `013_4b91683` starts from `4b9168378817658ad286d41f637daa87ccf7b9f5` (v0.11.0) on `design-docs/013_4b91683-single-module-infoschema`. The preparation target and intended implementation parent are `main`. The intended implementation branch is `feature/013_4b91683-single-module-infoschema`.
- The request selects a feature campaign for the InfoSchema overhaul discussed in chat. The design uses one registered `pragma_schema` module, named backing instances with source-specific columns, and companion views usable with either `trusted_schema` setting.
- The accepted baseline is described by [PROJECT](PROJECT.md), [ARCHITECTURE](ARCHITECTURE.md), [SPEC](SPEC.md), and [the implementation](../../src/infoschema.c). Active preparation sources are owned by this campaign on its preparation branch. The repository already has its established provenance branch.

## Current control

- Interactive, one-pass preparation using the new campaign's brief review checkpoint.
- Tracking enabled under project instructions. The preparation milestone and all nine FDOCS issue memberships were verified. [Preparation milestone](https://github.com/pchemguy/SQLiteInfoSchema/milestone/29)
- This opening covers the first feature brief and ends at review. Architecture, specification, and product work depend on the accepted scope.

## Decisions and applicability

- The feature's objective is one InfoSchema registration in `PRAGMA module_list` with source-specific SQL columns.
- Proposal for the brief: create the backing instances through the existing common activation path. Keep application-facing companion views with the same names, projections, and activation settings.
- Open compatibility choice: retire the direct `is__*` shortcuts or define a separate compatibility policy. Stored SQL in the main database needs its own migration path because it may depend on the eponymous shortcuts without the companion attached.

## Stage evidence

| Stage | Source and outcome |
| --- | --- |
| FDOCS-001 | Accepted baseline and campaign identity verified. Nine associated issues were read back under milestone 29. Context, task list, and handoff established. |
| FDOCS-002 | [Feature brief](FEATURE.md) proposed. Its scope was checked against the baseline. The shortcut retirement and migration policy await human review. See [issue #107](https://github.com/pchemguy/SQLiteInfoSchema/issues/107). |
| FDOCS-003–009 | Pending. |
