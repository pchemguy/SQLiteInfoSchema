# Historical Phase 9 implementation tasks

The [project task list](../../TASKS.md#phase-9--information-schema-inventories) owns the incorporated work.

## Phase 9 — Information schema inventories

- [x] Phase 9 — Information schema inventories
    - [x] Milestone 9.1 — Inventory views and matching virtual tables
        - [x] T-041 — Rename the public virtual tables
            Depends on accepted preparation published to `main`, implementation authorization and verified Phase 9 tracking. Apply the eleven registration renames and update the existing tests, runtime probes and direct-query examples. Publish the complete migration mapping in the README.
            Verify same-connection results, column metadata, direct and stored queries, and the expected failure for stored SQL still using each old name before migration. Run the existing suites against a custom SQLite rebuild.
            Verification: The custom GCC/Conda build (SQLite source f39db0687e78bd8) passed 102 pytest cases from both pytest roots. The tests verify all eleven registrations and stored view migrations at trusted_schema=OFF. Python mapped the exact candidate library.
        - [x] T-042 — Create the six inventory views during activation
            Depends on T-041. Extend the existing initializer to create the requested views with the saved alias and normalized prefix and the exact names, columns and order in [FEATURE-SPEC.md](FEATURE-SPEC.md).
            Verify both trust settings and live inventories, default and custom prefixes, `is__` and `IS__` normalization, and repeated activation using the effective prefix, both opt-outs, reset, external detach and reconstruction inside a savepoint. Verify the complete set survives rollback while caller writes roll back. Deny a later view creation and check error and recovery behavior. Record the 9.1 exit result.
            Verification: Both GCC/Conda variants passed 107 tests at both pytest roots. Six targeted cases demonstrated the missing behavior on the T-041 build. See the [milestone report](9.1.md).
    - [x] Milestone 9.2 — Phase review
        - [x] T-043 — Verify Phase 9 and prepare the release
            Depends on T-042 and verified closure of 9.1. Run the custom build and suite across the platform and activation coverage in [FEATURE-PLAN.md](FEATURE-PLAN.md). Reconcile live docs and campaign evidence, update `VERSION` and `RELEASE-NOTES.md`, and verify artifact filenames and checksum.
            Integrate the verified phase, tag the exact default-branch release commit, and publish and verify the release.
            Verification: The default and compile-omitted Linux GCC and native Windows MSVC builds each passed 107 tests from both pytest roots. Verified the no-README layout with one expected skip, all 24 activation checks with SQLite debug assertions, and the stable release asset names and checksum. [Phase review](PHASE-REPORT.md).
