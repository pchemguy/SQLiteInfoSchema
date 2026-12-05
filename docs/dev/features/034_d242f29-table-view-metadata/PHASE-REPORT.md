# Phase 1 review — Companion table and view metadata

Reviewed `062849f35d1946e9d25e304bdae59f3e00fcf07a` against the [feature contract](FEATURE-SPEC.md) and [delivery evidence](1.1.md).

| Area | Verification |
| --- | --- |
| SQL contract | Both helpers declare and return the approved six columns and one hidden selector. Tests confirm native classification, generated and hidden columns, STRICT and WITHOUT ROWID flags, attached schema names, live visibility, public projections, and companion stats parity. |
| Error and consumer behavior | Both trust settings, authority denial and recovery, and the focused shadowing cases pass. SQLite may initially return zero columns for a same-named attached view, and the helper reports the native result. |
| Regressions | 206 tests passed from both pytest roots with startup activation enabled and compiled out on Linux GCC. The suite includes shell, native cursor, fault and read-only checks. Windows native execution was unavailable. |
| Package | The source candidate matches the tracked delivery C file and its SHA-256 manifest. The filename checker passed 38 contract vectors, rejected a versioned candidate even with a matching expected list, and accepted `infoschema.c` and `infoschema.c.sha256`. |
| Incorporation | The current architecture, component design, specification, delivery checks and public SQL references describe the verified behavior. The archived preparation and execution records retain the feature evidence. |

The reviewed phase is ready for integration after the review issue and milestone close. Release assets are regenerated from the integrated release commit and checked again before publication.
