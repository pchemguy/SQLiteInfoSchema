# Feature 034 implementation tasks

Follow [FEATURE-PLAN](FEATURE-PLAN.md), [FEATURE-SPEC](FEATURE-SPEC.md), and the [repository layout](layout.md).

## Phase 1 — Companion table and view metadata

- [ ] Phase 1 — Companion table and view metadata
    - [x] Milestone 1.1 — Companion relation metadata
        - [x] T-089 — Extend the companion relation helpers
            Deliver both expanded projections and filter through existing activation, catalog and stats paths. Verify the metadata, schema and authorization matrix, public projections and stats parity. Update usage and comparison SQL. Record focused checks and both rebuilt Linux suites in `docs/dev/features/034_d242f29-table-view-metadata/1.1.md` and refresh the handoff.
            The [milestone report](features/034_d242f29-table-view-metadata/1.1.md) records both passing Linux builds.
    - [ ] Milestone 1.2 — Phase review
        - [ ] T-090 — Verify and incorporate companion relation metadata
            Depends on T-089 and closure of milestone 1.1. Review the implemented contract, rerun regression checks, verify the source and SHA-256 package, incorporate current design and usage, and archive the completed feature with phase and implementation reports.
