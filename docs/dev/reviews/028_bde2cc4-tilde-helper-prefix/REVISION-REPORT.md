# Revision report for the `~` helper prefix

## Campaign and result

Campaign `028_bde2cc4` follows the [approved revision plan](REVISION-PLAN.md). It starts at `bde2cc4aeeced2ecab23cf7c3f4da655f85f3b84` and runs on `revision/028_bde2cc4-tilde-helper-prefix` for integration into `main`. The maintainer authorized implementation.

## Revision evidence

| Action | Result | Verification |
| --- | --- | --- |
| V-001 | The [specification](../../SPEC.md) defines the twelve fixed `~` names and their double-quoted SQL spelling. | Compared all twelve suffixes with the current C declarations and checked the diff. Published specification commit `cfb56fa981728394db40f105a57325c8895271b4` and verified its integration into `main` at `e9463c08a695e7f425f536f557bc858ba40ffe46`. |
| V-002 | The [C source](../../../../src/infoschema.c) creates twelve `~` backing tables and quotes them in every generated view. Updated the [README](../../../../README.md) and direct test callers. | Compared the twelve definitions, quoted view sources, and documented names. Tests confirmed the exact helper set, unchanged module registry, and successful activation with `zz__` as a public view prefix. |
| V-003 | Rebuilt the Linux GCC custom SQLite runtime and verified the revised candidate. | `python3 -m pytest -q -p no:cacheprovider --tb=short` passed all 195 tests from the repository root and `infoschema/`. Coverage includes both trust settings, schema overrides, activation and detach, authorizer failures, native cursor, fault and read-only checks, shell parity, and README examples. |

## Composition and integration

The GCC build reported source ID `2026-12-03 21:45:30 11052f14bb7032e359c1d874322142a8e8214d0d0bc01fe00e2f9099ecc67beb` and confirmed `EXTRA_AUTOEXT`. With `trusted_schema=OFF`, the shell returned a table from a second attached schema through `metadata."~tables"('aux')` and listed `zz__tables` as a view and `~tables` as a table. The verified revision integrates into `main`. Git records its explicit merge and parents.

Verification ran on Linux with GCC. Native Windows MSVC execution was outside this verification run.
