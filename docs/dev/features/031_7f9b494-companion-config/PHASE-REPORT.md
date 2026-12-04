# Phase 1 review — SQL-controlled system-object filtering

Reviewed `4e5f45f` against the [feature specification](FEATURE-SPEC.md), [component design](FEATURE_DECOMPOSITION.md), and [milestone report](1.1.md).

| Area | Evidence |
| --- | --- |
| SQL values and lifecycle | Verified the regular strict table, plain insert replacement, integer-only setting, hidden default, caller rollback, repeated activation, failure cleanup, connection isolation, and detachment/recreation. |
| Catalog and stats | Verified qualified config reads and separate effective schema selection, independent provider behavior, and parity between listings and stats under both trust modes. The full catalog still exposes native catalog rows. |
| Regression | Reran all 201 pytest tests from both working directories against both rebuilt GCC runtimes. Tests include shell and application comparisons and the native callback, fault and read-only probes. Windows execution was unavailable. |
| Source package | Compared `infoschema.c` with the reviewed tracked source and checked the SHA-256 manifest. The filename gate passed 38 contract vectors, rejected a versioned candidate, and accepted both required basenames. |
| Incorporation | Reconciled the current design, specification, delivery plan, tasks and reference queries. Retained the feature documents and task evidence in this archive. |

The completed phase returns to `main` after verified task and milestone closure.
