# Inventory views preparation

| Item | Record |
| --- | --- |
| Campaign | `007_898313b` |
| Baseline and target | `main` at `898313b6178125465b1c3fbb361252db7fd2c458` (v0.8.2) |
| Preparation | `design-docs/007_898313b-inventory-views` |
| Implementation | `feature/007_898313b-inventory-views` from the published preparation merge |
| Archive | `docs/dev/features/007_898313b-inventory-views/` |
| Tracking | [Milestone 26](https://github.com/pchemguy/SQLiteInfoSchema/milestone/26) and nine verified FDOCS issue associations |
| Mode | Autodoc, one pass. The maintainer approved the brief and selected autodoc. Stop after FDOCS-008 before package QC. |

The maintainer requested six inventory views in the configured information schema, then directed that each backing virtual table keep its `is_` prefix and match its view's base name.

FDOCS-001 inspected the v0.8.2 implementation and activation contract, confirmed the scope and branch baseline, reused the project disclosure and provenance, and read back all nine preparation issues under milestone 26. [FDOCS-001](https://github.com/pchemguy/SQLiteInfoSchema/issues/92) is closed after published readback.

FDOCS-002 proposes the [feature brief](FEATURE.md) and the maintainer approved it with “OK. Switch to autodoc”. On the v0.8.2 build, a shell probe rejected stored views over each of the six direct PRAGMA sources with `trusted_schema=OFF`. The corresponding six views over the existing innocuous inventory vtabs all returned rows under that setting. The proposed backing uses the requested matching vtab names. The proposal treats the renames as replacements and calls out migration of stored SQL.

## Stage evidence

| Stage | Assessment |
| --- | --- |
| FDOCS-002 | The maintainer accepted the brief at e7dd29c and selected autodoc for the remaining documents. |
| FDOCS-003 | Existing architecture accepted for reuse. The in-memory companion, connection-local state, ownership marker and innocuous SQL virtual table layer already provide the required boundaries. The view-set expansion uses the same activation entry points. |
| FDOCS-004 | The decomposition records the two affected owners and the full initialization boundary. Public SQL consists of the six view names and four renamed vtabs. |
| FDOCS-005 | Reviewed the proposed SPEC against the brief, existing activation behavior, and the live shell probe. It defines exact names, columns/order, migration, trust behavior, lifecycle, error handling and an observable verification set. |
| FDOCS-006 | Reviewed the single additive phase and its rename migration. The plan sequences virtual-table registration, activated views and phase review, with the established release and tracking gates. |
| FDOCS-007 | The existing repository layout is sufficient. The plan now maps source, direct queries, activation, stored SQL, public docs and the release to their established files. Reviewed the combined plan and layout against the SPEC. |
| FDOCS-008 | Reviewed the executable tasks against the SPEC and plan. Task IDs follow T-040, each deliverable has one owner, and checks cover rename consumers, view-set creation, savepoint rollback and release readiness. The pass stops before FDOCS-009. |

Next checkpoint after the autodoc pass was final package QC, FDOCS-009.

An additional shell probe reproduced a circular view at the valid prefix `is_`. The decomposition and SPEC preserve that prefix with a distinct internal registration of the same vtab definition. The [SPEC review](FEATURE-SPEC-REVIEW-REPORT.md), [plan and layout review](FEATURE-PLAN-REVIEW-REPORT.md), and [task review](FEATURE-TASKS-REVIEW-REPORT.md) record the scoped checks for the updated source. Package QC followed this scoped review.

## Scope amendment

The maintainer directed that the virtual table prefix change from `is_` to `is__` and that the requested view prefix `is__` use a single underscore. This supersedes the earlier alternate-registration proposal. The scope includes all eleven currently prefixed vtabs, retains `main_sqlite_schema`, and retains the expanded inventory base names. The SQLite identifier comparison is case-insensitive, so the normalized prefix drops its last underscore while keeping the supplied letter case. Comparison and persistence use the effective prefix. The brief, contract, decomposition, plan and tasks reflect the amendment. Scoped reviews were refreshed. Final package review followed this amendment.

## Final package review

The maintainer approved proceeding to the final preparation check. FDOCS-009 passed against `51d017bd890ca4850ab5c43aba98d6fad7b7ffa1`. The [package report](FEATURE-QC-REPORT.md) records traceability, tracking, regression evidence and scope. Preparation integration targets `main` at `6bb8f53280d15cde2ae5e8b4d3f77db2b6f1aef0` and preserves its intervening note edit. The preparation merge is `93c1e56`. The maintainer subsequently authorized the implementation range.
