# Feature 034 implementation tasks

This completed feature checklist is a historical snapshot.

Follow [FEATURE-PLAN](FEATURE-PLAN.md), [FEATURE-SPEC](FEATURE-SPEC.md), and the [repository layout](../../layout.md).

## Phase 1 — Companion table and view metadata

- [x] Phase 1 — Companion table and view metadata
    - [x] Milestone 1.1 — Companion relation metadata
        - [x] T-089 — Extend the companion relation helpers
            Deliver both expanded projections and filter through existing activation, catalog and stats paths. Verify the metadata, schema and authorization matrix, public projections and stats parity. Update usage and comparison SQL. Record focused checks and both rebuilt Linux suites in `docs/dev/features/034_d242f29-table-view-metadata/1.1.md` and refresh the handoff.
            The [milestone report](1.1.md) records both passing Linux builds.
    - [x] Milestone 1.2 — Phase review
        - [x] T-090 — Verify and incorporate companion relation metadata
            Depends on T-089 and closure of milestone 1.1. Review the implemented contract, rerun regression checks, verify the source and SHA-256 package, incorporate current design and usage, and archive the completed feature with phase and implementation reports.
            The [phase review](PHASE-REPORT.md) and [implementation report](IMPLEMENTATION-REPORT.md) record the completed checks.
