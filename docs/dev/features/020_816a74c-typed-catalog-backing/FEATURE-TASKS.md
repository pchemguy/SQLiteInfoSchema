# Typed catalog feature tasks

- [x] Phase 14 — Typed catalog backing
    - [x] Milestone 14.1 — Typed catalog instances and views
        - [x] T-056 — Add the schema-aware typed catalog instances
            - Depends on accepted preparation, completed Phase 13, and verified Phase 14 tracking. Implement and verify the schema input, declarations, projections, ordering, filters, and error propagation.
            - Verification: The four cases failed at instance creation on v0.15.0. The rebuilt default Linux variant passed all 157 cases, including quoted names, defaults, correlated scans, and authorization recovery.
        - [x] T-057 — Migrate the four companion catalog views
            - Depends on T-056. Install the four local helpers and route each view through its helper. Verify aliases, view prefixes, both trust settings, and activation rollback and retry.
    - [x] Milestone 14.2 — Phase review and release
        - [x] T-058 — Verify Phase 14 and prepare v0.16.0
            - Depends on T-057 and closure of 14.1. Verify the build matrix, incorporate the feature into the canonical documents, and validate release assets.
            - Verification: See the [phase review](PHASE-REPORT.md).
