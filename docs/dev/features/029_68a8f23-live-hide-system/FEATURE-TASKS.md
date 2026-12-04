# Feature 029 implementation tasks

This completed feature checklist is a historical snapshot.

Follow the [feature plan](FEATURE-PLAN.md), [specification](FEATURE-SPEC.md), and [repository layout](../../layout.md).

## Phase 1 — Live visibility and matching catalog statistics

- [x] Phase 1 — Live visibility and matching catalog statistics
    - [x] Milestone 1.1 — Live filter and helper-backed stats
        - [x] T-084 — Apply the live system-object visibility flag
            Register the new `isa()` arity, apply the validated flag to the owned companion, and make its table and index helpers observe it without altering standalone providers. Verify omitted and explicit modes, runtime updates, input failures, attachment identity, and connection isolation in [activation tests](../../../../infoschema/tests/test_activation.py) and [catalog tests](../../../../infoschema/tests/test_catalog.py).
            The rebuilt GCC runtime passed 94 activation, catalog, and native cursor tests.
        - [x] T-085 — Count catalog helper rows in companion stats
            Depends on T-084. Implement the four qualified helper counts with `UNION ALL` in the companion stats query. Preserve the independent stats path, schema overrides, ordered result, and public view defaults. Verify both trust settings, modes and schemas, authorization and recovery in [statistics tests](../../../../infoschema/tests/test_stats.py), and update the [README](../../../../README.md) and [reference queries](../../spec/shortcuts.md).
            Review the combined milestone and record focused checks, regressions, and any limits in `docs/dev/features/029_68a8f23-live-hide-system/1.1.md` and refresh [HANDOFF](../../HANDOFF.md) before completion.
            The [milestone report](1.1.md) records 198 passing tests at both pytest roots.
    - [x] Milestone 1.2 — Phase review
        - [x] T-086 — Verify the live visibility and stats phase
            Depends on T-085 and closure of milestone 1.1. Review the complete contract against the accepted specification, run the full pytest suite against the rebuilt SQL shell and library, and resolve failures. Verify the source and checksum package. Incorporate the accepted feature into the main documents, refresh the handoff, and record the phase and final implementation reports under `docs/dev/features/029_68a8f23-live-hide-system/`.
            The [phase review](PHASE-REPORT.md) and [implementation report](IMPLEMENTATION-REPORT.md) record the completed verification.
