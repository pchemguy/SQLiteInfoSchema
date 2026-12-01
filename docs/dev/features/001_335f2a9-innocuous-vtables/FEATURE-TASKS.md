# Phase 5 implementation tasks

Historical campaign checklist. The current project task owner is [TASKS.md](../../TASKS.md).

These tasks implement the [stored-schema specification](FEATURE-SPEC.md) and [phase plan](FEATURE-PLAN.md). The last completed main task is T-028.

## Phase 5 — Stored-schema reflection

- [x] Phase 5 — Stored-schema reflection
    - [x] Milestone 5.1 — Stored-schema access
        - [x] T-029 — Configure the shared virtual-table constructor
            After T-028, apply the innocuous option in the shared xConnect, propagate the original configuration error, and retain ownership until success. Exercise the option, injected failure and healthy retry in the existing native callback probe. Check the custom SQLite runtime and earlier regressions.
            **Verification.** The new native callback assertion failed on the released constructor, then passed with the configuration call. An injected SQLITE_AUTH returned through xConnect with an empty output pointer, followed by a successful retry. All 50 existing tests passed on the rebuilt custom SQLite 3.55.0, and a stored view read the registered abs function with trusted_schema off.
        - [x] T-030 — Verify stored and attached SQL consumers
            After T-029, verify all public shortcuts through reopened persistent views and firing triggers and through caller-created in-memory info_schema views at both trust settings. Compare actual rows and connection-local behavior, test an authorizer denial and recovery, document the usage and record the 5.1 milestone review.
            **Verification.** All eleven tables matched the same-connection reference through reopened views, firing triggers and attached companion views at both trust settings. Catalog denials reached both direct and stored reads and recovered. The root and nested pytest runs each passed 72 tests. [Milestone review](5.1.md)
    - [x] Milestone 5.2 — Phase review
        - [x] T-031 — Review and integrate stored-schema reflection
            After T-030 and closure of milestone 5.1, review and run the complete custom-build suite, reconcile the main contracts and tasks, archive accepted feature sources, record the phase and final reports and prepare v0.5.0 release notes and checked source assets. Release publication follows the verified main merge.
            **Verification.** Linux GCC and native Windows MSVC each passed 72 tests from both pytest roots. The missing-README layout passed 71 with one skip on each platform. Checked the unchanged query definitions, original error handling, package hash and asset naming gate. [Phase review](PHASE-REPORT.md) and [implementation report](IMPLEMENTATION-REPORT.md).
