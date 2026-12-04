# Feature 031 implementation tasks

Follow the [feature plan](FEATURE-PLAN.md), [specification](FEATURE-SPEC.md), and [repository layout](layout.md).

## Phase 1 — SQL-controlled system-object filtering

- [ ] Phase 1 — SQL-controlled system-object filtering
    - [x] Milestone 1.1 — Companion configuration and filter
        - [x] T-087 — Create the companion configuration and apply its catalog filter
            Add the companion table through the existing activator and read the setting in the companion table and index scans. Verify plain insert replacement, integer validation, the default and both values, transaction and attachment lifecycle, prefix and alias behavior, schema overrides, both trust settings, independent providers, and stats parity. Update the README and reference queries. Retain the focused checks, regressions, and limits in `docs/dev/features/031_7f9b494-companion-config/1.1.md` and refresh the handoff.
            The [milestone report](features/031_7f9b494-companion-config/1.1.md) records 201 passing tests under both startup build policies.
    - [ ] Milestone 1.2 — Phase review
        - [ ] T-088 — Verify and incorporate the companion configuration phase
            Depends on T-087 and closure of milestone 1.1. Review the complete contract against the accepted specification, rerun the full suite against rebuilt runtimes, and verify the source and checksum package. Incorporate the settled scope in the current documents, archive the completed feature package, and record the phase and implementation reports under `docs/dev/features/031_7f9b494-companion-config/`.
