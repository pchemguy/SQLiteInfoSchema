# Deliver the named catalog backing module

## Phase 10. Catalog backing for the information schema

| Milestone | Outcome | Exit evidence |
| --- | --- | --- |
| 10.1 Named catalog and companion activation | `pragma_schema` creates read-only named catalog instances. The common activation path builds `_catalog` before `main_schema`. | Verify optional source names, independent cursors, authorization, trust settings, the existing shortcut surface, and the companion's ownership and transaction behavior. Compare the direct and view projections with the native catalog. |
| 10.2 Phase review and release | Deliver the verified catalog stage through the existing built-in SQLite integration and publication process. | Run the full custom SQLite suite on Linux GCC and Windows x64 MSVC, including activation enabled and compiled out, both pytest roots, and the workspace without the root README. Record the actual binary, SQLite source ID, interpreter, tested commit, and release asset checks. |

## Delivery order

1. Confirm that GitHub tracking for Phase 10 is ready and the feature preparation has been integrated. Implement module registration and prove the direct named catalog path against SQLite before the companion depends on it.
2. Install the backing instance in the common activation batch. Verify manual and automatic activation, including rollback of caller transactions and savepoints, cleanup on table and view creation failures, and read-only main database startup. Keep the existing companion and shortcut regression suite relevant.
3. Review the composed phase, incorporate the accepted feature into the live project documents, and publish the verified release through the existing source and checksum process.

## Layout

Apply the established [repository layout](../../layout.md). The module implementation and activation builders belong in [`src/infoschema.c`](../../../../src/infoschema.c), which remains the single distributed source. Catalog, activation, and registration tests belong in the established [pytest suite](../../../../infoschema/tests), including native callback checks under `infoschema/tests/native/` where appropriate. Update [README](../../../../README.md) with runnable named-catalog and activation examples and keep SQL contracts in the project's specification.

[Feature specification](FEATURE-SPEC.md) · [Baseline delivery rules](../../PLAN.md)
