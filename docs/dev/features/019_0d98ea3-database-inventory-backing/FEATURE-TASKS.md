# Database inventory feature tasks

- [x] Phase 13 — Database inventory backing
    - [x] Milestone 13.1 — Database instance and view
        - [x] T-053 — Add the native database inventory instance
            - Depends on accepted preparation, completed Phase 12, and verified Phase 13 tracking. Add and verify the native source, shape, connection scope, and authorization behavior.
            - Verification: The new test failed against revision 018 at instance creation. The rebuilt default Linux variant passed all 150 cases, including native parity across two connections and denied read recovery.
        - [x] T-054 — Migrate the companion databases view
            - Depends on T-053. Create the local instance during activation and select it through the existing view name and ordering. Verify custom aliases, prefixes, trust settings, live attachments and creation failure.
            - Verification: Both Linux variants passed all 153 cases from both pytest roots. The migrated view uses live native rows while a same-named table shadows the table-valued PRAGMA. See the milestone report.
    - [x] Milestone 13.2 — Phase review and release
        - [x] T-055 — Verify Phase 13 and prepare v0.15.0
            - Depends on T-054 and closure of 13.1. Verify both Linux configurations, reconcile canonical docs, archive the feature and verify release assets.
            - Verification: See the [phase review](PHASE-REPORT.md).
