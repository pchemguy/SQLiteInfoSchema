# Revision 030 verification

## V-001 — v0.19.0 baseline

The C source at the opening commit and tag `v0.19.0` had the same blob (`c510bc8842acf20de8207e1366981eca0a4cf4ef`). In both cached GCC builds the bundled source differed only by the harness's header and entry-point rewriting. The shell returned SQLite source ID `2026-12-03 21:45:30 11052f14bb7032e359c1d874322142a8e8214d0d0bc01fe00e2f9099ecc67beb` and `sqlite_compileoption_used('EXTRA_AUTOEXT') = 1`.

Ran `/usr/bin/python3 -m pytest -q -p no:cacheprovider --tb=short` from the repository root with `INFOSCHEMA_BUILD` and `LD_LIBRARY_PATH` pointing to each build and its library directory. The omitted build also used `INFOSCHEMA_TEST_COMPILE_OMIT=1`.

| Linux build | Baseline result |
| --- | --- |
| GCC with startup activation | 198 passed |
| GCC with `SQLITE_OMIT_INFOSCHEMA_AUTOACTIVATE` | 198 passed |

The suite exercises startup with and without the environment opt-out, manual and repeated activation, detachment, and stats reads for `main` and `aux` under both trust settings. These checks did not reproduce the crash. The reported failure remains unconfirmed and the Windows build was unavailable.
