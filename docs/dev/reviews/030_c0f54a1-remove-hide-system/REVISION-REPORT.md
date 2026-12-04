# Revision 030 verification

## V-001 — v0.19.0 baseline

The C source at the opening commit and tag `v0.19.0` had the same blob (`c510bc8842acf20de8207e1366981eca0a4cf4ef`). In both cached GCC builds the bundled source differed only by the harness's header and entry-point rewriting. The shell returned SQLite source ID `2026-12-03 21:45:30 11052f14bb7032e359c1d874322142a8e8214d0d0bc01fe00e2f9099ecc67beb` and `sqlite_compileoption_used('EXTRA_AUTOEXT') = 1`.

Ran `/usr/bin/python3 -m pytest -q -p no:cacheprovider --tb=short` from the repository root with `INFOSCHEMA_BUILD` and `LD_LIBRARY_PATH` pointing to each build and its library directory. The omitted build also used `INFOSCHEMA_TEST_COMPILE_OMIT=1`.

| Linux build | Baseline result |
| --- | --- |
| GCC with startup activation | 198 passed |
| GCC with `SQLITE_OMIT_INFOSCHEMA_AUTOACTIVATE` | 198 passed |

The suite exercises startup with and without the environment opt-out, manual and repeated activation, detachment, and stats reads for `main` and `aux` under both trust settings. These checks did not reproduce the crash. The reported failure remains unconfirmed and the Windows build was unavailable.

## V-002 — Remove the visibility setting

The activation function registers only arities zero, one, and two. Valid calls on a verified owned companion return zero without changing it. The C table and index definitions apply the same literal-underscore `sqlite_*` filter for companion and independent instances. Only the stats helper uses the attachment token. Its schema-aware catalog counts still come from the corresponding helpers through `UNION ALL`.

Updated the README, specification, architecture, decomposition, delivery plan, tasks, reference SQL, and affected tests. The suite checks rejection of a third argument, fixed filtering after repeated activation and detachment, and preservation of names such as `sqliteXdemo` and `sqliteXcode`. Under both trust settings, the stats test checks each helper count for `main` and `aux`, with distinct table and index totals, and verifies authorizer denial and recovery through the index helper.

Verification after the source and test changes returned 198 passed for each GCC startup policy from the repository root.

## V-003 — Final verification

Rebuilt SQLite 3.55.0 from the revised source using the GCC harness command `./sqlite_build.sh --preset bare`, with the Info Schema extension and extra auto-extension dispatcher enabled. The startup-enabled build used `CFLAGS=-O0`. The startup-omitted build also defined `SQLITE_OMIT_INFOSCHEMA_AUTOACTIVATE`. Ran the same pytest command as in V-001 from both supported working directories.

| Linux build | Repository root | `infoschema/` |
| --- | --- | --- |
| GCC with startup activation | 198 passed | 198 passed |
| GCC with startup activation omitted | 198 passed | 198 passed |

The full suite includes native callback and fault probes, stored-view checks under both trust settings, schema override and transaction checks, and shell comparisons. The source, tests, and current design and usage docs contain no visibility-option references. The diff leaves the prior release and closed campaign records intact.

The candidate passed all available checks for return to `main`. The maintainer's reported crash was unobserved before and after the change on Linux. Windows and DB Browser were unavailable for verification.
