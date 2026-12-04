# Revision report for the `zz__` helper prefix

## Campaign and result

Campaign `027_cf13937` follows the [approved revision plan](REVISION-PLAN.md). It starts at `cf13937227f86198645217d30a61ede44383dd30` and runs on `revision/027_cf13937-zz-helper-prefix` for integration into `main`. The maintainer authorized implementation of revision 027.

## Revision evidence

| Action | Result | Verification |
| --- | --- | --- |
| V-001 | The [specification](../../SPEC.md) defines the twelve fixed `zz__` helper names and their mappings. | Compared all twelve suffixes with the current C declarations and checked the diff. Published specification commit `2e32160770152598823f1e1806d97eacfe93dc9d` and verified its integration into `main` at `31efe2f5232d7418f0642bcfa236986bfe8fa479`. |
| V-002 | The [C source](../../../../src/infoschema.c) creates twelve `zz__` virtual tables, and each public view selects from its matching helper. Updated the [README](../../../../README.md) and [tests](../../../../infoschema/tests/) that address the helpers. | Cross-checked the generated table names, view sources, and documented mappings. Activation tests confirmed the exact helper set, unchanged module registration, detach and recreate, and cleanup followed by a successful retry after a colliding custom view prefix. |
| V-003 | Rebuilt the Linux GCC custom SQLite runtime and checked the complete candidate. | `python3 -m pytest -q -p no:cacheprovider --tb=short` passed all 195 tests from both the repository root and `infoschema/`. Coverage includes both trust settings, schema overrides, native cursor, fault and read-only checks, shell parity, and README examples. |

## Composition and integration

The GCC build reported source ID `2026-12-03 21:45:30 11052f14bb7032e359c1d874322142a8e8214d0d0bc01fe00e2f9099ecc67beb` and confirmed `EXTRA_AUTOEXT`. The current source, tests, README, and specification contain no references to the retired helper names. The verified revision integrates into `main`. Git records its explicit merge and parents.

Verification ran on Linux with GCC. Native Windows MSVC execution was outside this verification run.
