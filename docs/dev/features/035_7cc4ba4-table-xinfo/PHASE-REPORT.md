# Phase 1 review — Companion table xinfo

Reviewed `53b1d07f8e2af99efe6e5333420e739991d0deb6` against the [accepted contract](FEATURE-SPEC.md) and [delivery evidence](1.1.md).

| Area | Verification |
| --- | --- |
| SQL contract | The helper accepts the schema and table in the approved order and returns the seven columns of native `table_xinfo`. Tests cover ordered results, generated and hidden columns, views, virtual tables, correlated inputs, quoted names, missing tables, and invalid inputs. |
| Authority and activation | Both trust settings, the default and custom companion aliases, authorizer denial and recovery, and rollback on a failed helper creation pass. |
| Regressions | All 212 tests passed at both pytest roots in both Linux GCC startup configurations. The suite includes native cursor, fault and read-only checks. Direct shell queries also passed. Native Windows execution was unavailable. |
| Release candidate | The packaged C source matches the delivery commit and the SHA-256 manifest verifies. The filename gate passed 38 contract vectors, rejected a matching versioned inventory and accepted the two stable asset names. |
| Incorporation | The current design, construction plan, tasks, usage, and comparison SQL describe the verified helper. |

Integrate the verified phase after the review issue and milestone close. Regenerate the source and checksum from the release commit before publication.
