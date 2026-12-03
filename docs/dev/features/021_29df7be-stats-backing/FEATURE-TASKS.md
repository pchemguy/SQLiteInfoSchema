# Stats feature tasks

- [x] Phase 15 — Stats backing
    - [x] Milestone 15.1 — Stats instance and view
        - [x] T-059 — Add the schema-aware stats instance
            - Depends on accepted preparation, completed Phase 14, and verified Phase 15 tracking. Implement the native measurements and verify both schema-dependent and connection-wide results, argument handling, errors, and cursor isolation.
            - Verification: Both new cases failed at instance creation on v0.16.0. The rebuilt default Linux suite passed all 162 cases, including native inventory parity, quoted schema input, rollback, and denied-read recovery.
        - [x] T-060 — Migrate the companion stats view
            - Depends on T-059. Install the local helper and route the companion view through it. Verify aliases, prefixes, both trust settings, and activation error recovery.
            - Verification: Both Linux variants passed all 165 cases at both pytest roots. The local helper works from a stored view under either trust setting and uses the selected schema despite same-named temp tables.
    - [x] Milestone 15.2 — Phase review and release
        - [x] T-061 — Verify Phase 15 and prepare v0.17.0
            - Depends on T-060 and closure of 15.1. Verify both build variants, incorporate the feature into the canonical documents, and validate release assets.
            - Verification: See the [phase review](PHASE-REPORT.md).
