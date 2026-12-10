# README verification for optional capabilities

[Action A-001](REVISION-PLAN.md) addresses R01–R10 in the [README](../../../../README.md). Campaign `012_7cfb2c2` started from [7cfb2c2d498113a5e61351403ca864370c6de2f2](https://github.com/pchemguy/SQLiteInfoSchema/commit/7cfb2c2d498113a5e61351403ca864370c6de2f2). The [plan commit](https://github.com/pchemguy/SQLiteInfoSchema/commit/800bdb85a3cf3232cd5381faea297c8430ddcf40) precedes this revision on `revision/012_7cfb2c2-readme`, targeting `main`.

## Results

- R01, R06–R08 — The probe distinguishes module and scalar registration. The quick start links to the path reference beside stats. The introduction flags process access. The desktop section gives a version and path query and links to [prior Linux client checks](../../features/011_a05e84f-sqlite-path/4.2.md).
- R02 — Scanning every helper after detachment reproduced the seven missing companion view errors listed in the README. All helpers worked again after activation. The path scalar remained accessible.
- R03, R09 — The testing guide separates the full suite from manual-only checks and pairs the two pytest settings for a required path assertion. The Python example printed the expected bundled library path.
- R04–R05 — Compared the local wrapper and hook with the external MSVC and GCC drivers and hooks. The GCC check against `funcs` failed on the current extension. The documented replacement returned 1.
- R10 — The native guide follows the cursor and scalar examples in [infoschema.c](../../../../src/infoschema.c), including registration, lifetime, trust, build guards and independent checks.

## Linux verification

| Build | Environment enabled | Environment disabled |
| --- | --- | --- |
| Loadable, SQLite 3.46.1 | 120 passed | 117 passed, 3 skipped |
| Bundled, SQLite 3.50.4 | 120 passed | 117 passed, 3 skipped |

The disabled builds skipped two environment cases and the positive identity check. Temporary pytest checks covered the ten SQL blocks where applicable, the bundled Python example, registration changes, custom names, all view and helper column lists, local links and anchors. Additional checks confirmed the 0.4.0 registration pair, manual-only activation and the retained NULL measurement when lookup fails.

The existing README sections and two-part view reference remain in place. Client applications, native Windows builds and the full external GCC packaging workflow were not rerun. The external smoke query and manual-only pytest compatibility remain separate code changes. No runtime, test, build, version or prior campaign files changed.
