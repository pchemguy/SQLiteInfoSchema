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

## Phase 3 — Process environment

### Milestone 3.1 — Environment inventory

- [x] T-006 — Implement and review the optional environment inventory. Add guarded declarations and native scan callbacks in src/infoschema.c, register the innocuous helper and named view, and test both through SQL. Verify the platform separator, quoting, snapshot lifetime, activation and disabled builds. Record the milestone review and handoff.

### Milestone 3.2 — Phase review

- [x] T-007 — Verify and incorporate the environment inventory. Depends on T-006. Check cumulative pytest results across both build paths, native client behavior, source layout and release inputs. Incorporate contracts and user guidance, archive the campaign documents and publish the phase and implementation reports with the handoff.

[Milestone 3.1](features/009_3f2b71b-environ/3.1.md) · [Phase review](features/009_3f2b71b-environ/PHASE-REPORT.md) · [Implementation report](features/009_3f2b71b-environ/IMPLEMENTATION-REPORT.md)

## Phase 4 — SQLite binary path

### Milestone 4.1 — Binary path

- [x] T-008 — Implement and review SQLite binary path reporting. Add guarded native lookup, the innocuous scalar, the second stats measurement and SQL tests. Verify disabled builds, image identity, manual activation, trust, unavailable paths and unchanged reference rows. Record the milestone review and handoff.

### Milestone 4.2 — Phase review

- [x] T-009 — Verify and incorporate SQLite binary path reporting. Depends on T-008. Review both entry paths, the test matrix, desktop clients and release inputs. Update user and developer guidance, incorporate the accepted contract, archive the feature records and publish review evidence with the handoff.

[Milestone 4.1](features/011_a05e84f-sqlite-path/4.1.md) · [Milestone 4.2](features/011_a05e84f-sqlite-path/4.2.md) · [Phase review](features/011_a05e84f-sqlite-path/PHASE-REPORT.md) · [Implementation report](features/011_a05e84f-sqlite-path/IMPLEMENTATION-REPORT.md)
