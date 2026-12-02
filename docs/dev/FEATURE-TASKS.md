# Implementation tasks for information schema activation

The [Phase 8 plan](FEATURE-PLAN.md), [file allocation](FEATURE-PLAN.md#repository-layout), and [acceptance criteria](FEATURE-SPEC.md#acceptance) govern this work. The [main task history](TASKS.md#phase-7--main-schema-catalog) records completion through T-037.

## Phase 8 — Information schema activation

- [ ] Phase 8 — Information schema activation
    - [ ] Milestone 8.1 — Activate and configure the information schema
        - [ ] T-038 — Implement explicit activation and connection-local state
            Depends on T-037, approved preparation integrated into `main`, implementation authorization, and readback of Phase 8 tracking. Implement the shared C routine before `infoschemaInit` and register the three DIRECTONLY arities. Resolve the saved values, validate inputs, create the view, and implement replacement, reset, ownership, autocommit and error cleanup per the specification. Keep the native catalog registration first.
            **Verify** failure before the new SQL entry point exists, then exercise the arity, argument and error tests on the rebuilt custom library. Compare the view to the same-connection native projection at both trust settings. Cover repeated calls, changes, collision, external reattachment, detach denial, cleanup, transaction boundaries, retry and connection isolation. Check that stored views and triggers cannot invoke `isa`.
        - [ ] T-039 — Apply default startup activation and verify the opt-outs
            Depends on T-038. Add the guarded startup call to the existing initializer after registrations. Implement the per-open process environment check on Linux and Windows. Document the compile definition and runtime switch and add the runnable README examples. Reconcile only the prior fixtures that need a bare main connection. Verify the default attachment and additional function against the live metadata inventories.
            **Verify** default activation with the variable unset or empty, runtime omission with a nonempty value, changes between opens in one process, and the compile-omitted build. Confirm explicit calls still work with either opt-out. Observe an injected startup failure through the actual custom dispatcher and verify its original SQLite result and recoverable state. Run both pytest roots and the shell on the rebuilt artifacts.
            **Milestone exit.** Review the whole 8.1 change against the [specification](FEATURE-SPEC.md#acceptance). Repair blockers, demonstrate activation on two handles, record observed results and platforms in `docs/dev/features/004_3359bce-information-schema-activation/8.1.md`, and refresh [HANDOFF.md](HANDOFF.md).
    - [ ] Milestone 8.2 — Phase review
        - [ ] T-040 — Review Phase 8 and prepare the v0.8.0 release
            Depends on T-039 and verified closure of 8.1. Review the combined change. Verify custom Linux GCC/Conda and native Windows MSVC, both pytest roots and the supported workspace without a root README using the [build guide](../../tool/README.md#run-pytest-with-the-custom-library). Record the running SQLite source ID, interpreter, shell and mapped library. Reconcile the live project contracts, task evidence and accepted campaign archive.
            **Phase and release exit.** Set `VERSION` to `0.8.0` and document the new default, opt-outs and `isa` in `RELEASE-NOTES.md`. Exercise the release filename check on a temporary version-bearing name, then rebuild and verify the exact `infoschema.c` and `infoschema.c.sha256` pair from tracked source. Record the phase and final implementation reports and refresh the handoff. After verified integration into `main`, publish and read back v0.8.0 and verify the uploaded assets.
