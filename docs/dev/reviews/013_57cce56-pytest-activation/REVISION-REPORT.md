# Pytest compatibility verification

Revision `013_57cce56` completes [A-001](REVISION-PLAN.md) from [57cce5668a76bdc2e11839831b4507aed4e49a00](https://github.com/pchemguy/SQLiteInfoSchema/commit/57cce5668a76bdc2e11839831b4507aed4e49a00). The [plan commit](https://github.com/pchemguy/SQLiteInfoSchema/commit/f8132778803dae801dd730d465e4f4e3833d8822) precedes this action on `revision/013_57cce56-pytest-activation`, targeting `main`.

## Changes

- **R03.** [Session probes and connection fixtures](../../../../infoschema/tests/conftest.py) separate clean startup, explicit feature detection and inventory access. The startup probe observes the attachment before calling any activation function. The optional `INFOSCHEMA_EXPECT_AUTOACTIVATE` assertion detects a build with the wrong startup mode.
- [Activation tests](../../../../infoschema/tests/test_activation.py) inspect raw connections for runtime switch, legacy variable and naming behavior. Both modes check collisions and retry. A new test verifies absent helpers before manual activation and successful custom activation despite invalid startup settings. [Isolated environment tests](../../../../infoschema/tests/test_environ.py) explicitly activate before detaching.
- **R09.** The [image test](../../../../infoschema/tests/test_sqlite_path.py) fails if the caller specifies a path expectation and the build omits the feature. The [README](../../../../README.md#run-the-tests) documents automatic detection, explicit expectations and the updated GCC hook.

## Linux verification

The baseline manual-only loadable build with environment access reproduced 68 failures, 49 passes and 3 skips. The revised suite ran against unchanged C source. Both build settings were asserted in each run.

| Automatic activation | Environment | Loadable on SQLite 3.46.1 | Bundled SQLite 3.50.4 |
| --- | --- | --- | --- |
| Compiled in | Enabled | 121 passed | 121 passed |
| Compiled in | Disabled | 118 passed, 3 skipped | 118 passed, 3 skipped |
| Omitted | Enabled | 121 passed | 121 passed |
| Omitted | Disabled | 118 passed, 3 skipped | 118 passed, 3 skipped |

Disabled builds skipped two environment scans and the positive identity test. The manual-only builds defined `SQLITE_OMIT_INFOSCHEMA_AUTOACTIVATE` as 1 and 0 respectively. Both definitions omitted automatic activation. The enabled core runs required the exact loader path.

Two more full runs passed with inherited invalid names and runtime suppression, using automatic detection on a manual-only extension and an automatically activated core. A forced lookup failure passed all 121 tests with an empty expected path. Deliberate mismatches failed for both automatic activation expectations, required environment access on a disabled build, empty and nonempty path expectations on a disabled build and an incorrect path on an enabled build.

The change is limited to pytest, documentation and revision records. No product C code, build configuration or release files changed. Native Windows, macOS, BSD and desktop clients were outside this Linux verification.
