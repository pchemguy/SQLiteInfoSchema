# Implementation tasks

## Phase 1 — Reflection inventories

- [ ] Phase 1 — Reflection inventories

### Milestone 1.1 — Activation and collations

- [x] T-001 — Implement activation and the collations inventory. Deliver both initialization paths, template rendering, the shared cursor and lifecycle pytest coverage. Verify a real query through the public view and recovery after DETACH.

### Milestone 1.2 — Remaining inventories

- [x] T-002 — Add the other six inventories. Depends on T-001. Copy the test schema, compare all seven views against the reference SELECTs and verify two connections and interleaved scans.

### Milestone 1.3 — Phase review

- [ ] T-003 — Verify and package the initial scope. Depends on T-002. Run the cumulative tests, compile the core entry, document usage, and verify release source and checksum inputs.

Each delivery task includes review of its milestone's code, tests, milestone report and handoff. T-003 includes the cumulative phase and final implementation reports.
