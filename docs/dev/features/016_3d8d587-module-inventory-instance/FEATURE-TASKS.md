# Module inventory feature tasks

- [x] Phase 11 — Module inventory backing
    - [x] Milestone 11.1 — Module inventory instance
        - [x] T-047 — Add the native module inventory instance
            Depends on accepted preparation in main, completed Phase 10 and verified Phase 11 GitHub tracking. Add the separate declaration and native scan through the existing registration. Verify all names, the declaration, no registry pollution, live registry behavior, and error recovery.
            Verification: The new test failed on the baseline at table creation. The rebuilt Linux SQLite 3.55.0 passed 10 focused checks and all 126 tests. The instance returned the complete native registry without adding a registration, reflected later connection-local changes and recovered after authorization was restored.
        - [x] T-048 — Back the companion modules view with the local instance
            Depends on T-047. Create the instance during activation and preserve the view order and prefix while returning the complete unfiltered registry. Verify both trust settings, alias/prefix, transaction and failure recovery, and existing catalog behavior. Update usage and record the 11.1 exit.
            Verification: Both Linux activation variants passed all 131 pytest cases. [Milestone review](11.1.md).
    - [x] Milestone 11.2 — Phase review and release
        - [x] T-049 — Verify Phase 11 and prepare v0.13.0
            Depends on T-048 and verified closure of 11.1. Verify both Linux build variants and the available custom shell and library. Record platform limits. Incorporate the accepted feature and archive preparation records. Prepare release notes and verify the tracked source and checksum with stable asset names. Publish the release from integrated main.
            Verification: See the [phase review](PHASE-REPORT.md).
