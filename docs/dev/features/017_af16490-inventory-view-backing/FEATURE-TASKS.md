# Native inventory feature tasks

- [x] Phase 12 — Native inventory backing
    - [x] Milestone 12.1 — Inventory instances and views
        - [x] T-050 — Add four native inventory instance definitions
            Depends on accepted preparation in main, completed Phase 11 and verified Phase 12 tracking. Extend the existing registration and preserve the declared shapes. Verify native results, compile option projection, authorization and registry stability.
            Verification: The four new cases failed against v0.13.0 at instance creation. All 135 tests passed against the rebuilt Linux SQLite 3.55.0, including native parity, declared columns, first-scan registry stability, and authorizer denial and recovery.
        - [x] T-051 — Migrate the four companion inventory views
            Depends on T-050. Activate the four local instances and route each view through its instance. Verify aliases, prefixes, trust settings, live registrations, failure and retry, and view compatibility. Update usage and record the 12.1 exit.
            Verification: Both Linux activation variants passed all 140 pytest cases. [Milestone review](12.1.md).
    - [x] Milestone 12.2 — Phase review and release
        - [x] T-052 — Verify Phase 12 and prepare v0.14.0
            Depends on T-051 and verified closure of 12.1. Verify both custom Linux configurations and the shell. Reconcile canonical docs and archive the campaign. Prepare and verify the source and checksum for a release from integrated main.
            Verification: See the [phase review](PHASE-REPORT.md).
