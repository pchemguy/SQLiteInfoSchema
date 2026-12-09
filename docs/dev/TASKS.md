# Implementation tasks

## Phase 1 — Reflection inventories

- [x] Phase 1 — Reflection inventories

### Milestone 1.1 — Activation and collations

- [x] T-001 — Implement activation and the collations inventory. Deliver both initialization paths, template rendering, the shared cursor and lifecycle pytest coverage. Verify a real query through the public view and recovery after DETACH.

### Milestone 1.2 — Remaining inventories

- [x] T-002 — Add the other six inventories. Depends on T-001. Copy the test schema, compare all seven views against the reference SELECTs and verify two connections and interleaved scans.

### Milestone 1.3 — Phase review

- [x] T-003 — Verify and package the initial scope. Depends on T-002. Run the cumulative tests, compile the core entry, document usage, and verify release source and checksum inputs.

Each delivery task includes review of its milestone's code, tests, milestone report and handoff. T-003 includes the cumulative phase and final implementation reports.

## Phase 2 — Remaining inventories

### Milestone 2.1 — Canonical inventories

- [x] T-004 — Implement and review all eleven helpers and public views. Resolve dependent SELECT templates per successful activation. Check direct helper and public view parity on the fixture, custom naming, reactivation, independent connections and trusted_schema settings.

### Milestone 2.2 — Phase review

- [x] T-005 — Verify the cumulative implementation, run desktop and build checks, incorporate the accepted documents and prepare the source release. Depends on T-004.

[Milestone 2.1](features/004_e34749d-remaining-inventories/2.1.md) · [Phase review](features/004_e34749d-remaining-inventories/PHASE-REPORT.md)
