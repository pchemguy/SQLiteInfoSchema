# Phase 1 review — Relation column metadata

Reviewed `7b32b931c3a2a22aa7f442c475c46d970828b409` against the [accepted contract](FEATURE-SPEC.md) and [delivery evidence](1.1.md).

| Area | Verification |
| --- | --- |
| SQL contract | The table and view helpers use their corresponding catalog memberships, preserve the native seven column fields, and return the correct leading relation name. Tests cover schema defaults, same-named relations across databases, hidden and generated columns, and live visibility. |
| Authority and lifecycle | Both trust settings, custom naming, authorizer denial and recovery, source ownership, read-only access, and activation rollback passed. |
| Regressions | All 221 tests passed at both pytest roots in both Linux GCC startup configurations. Both shells returned the expected main and attached metadata. Native Windows verification was unavailable. |
| Release candidate | The packaged source matches the verified delivery commit and its SHA-256 manifest. The filename check passed 38 contract vectors, rejected a matching versioned inventory, and accepted both stable asset names. |
| Incorporation | The active design and acceptance documents, user examples and independent SQL references describe the delivered behavior. |

The verified review precedes hosted closure and default-branch integration. The release source and checksum are regenerated from the release commit.
