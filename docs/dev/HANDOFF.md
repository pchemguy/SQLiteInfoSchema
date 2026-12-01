# SQLite Info Schema feature handoff

The maintainer opened campaign `002_c0633ee` to prefix every public reflection table name with `is_`. The released starting point is [v0.5.0](https://github.com/pchemguy/SQLiteInfoSchema/releases/tag/v0.5.0). The [previous handoff](https://github.com/pchemguy/SQLiteInfoSchema/blob/c0633ee54be6dfe1e7525cbe272628e3d20b2fc2/docs/dev/HANDOFF.md) records the verified stored-view and trigger support.

The preparation branch `design-docs/002_c0633ee-is-vtable-prefix` starts from `main` at `c0633ee54be6dfe1e7525cbe272628e3d20b2fc2` and targets `main`. The [preparation record](FEATURE_PREPARATION.md) links the [milestone](https://github.com/pchemguy/SQLiteInfoSchema/milestone/17), source evidence and [nine documentation stages](FEATURE_DOCS_TASKS.md). The [feature brief](FEATURE.md), Git blob `c4a706678266f440f0099e411f6ea5c142ea0e0a`, is published for its first review under [FDOCS-002](https://github.com/pchemguy/SQLiteInfoSchema/issues/52).

[FDOCS-001](https://github.com/pchemguy/SQLiteInfoSchema/issues/51) is complete. The [pending decision](https://github.com/pchemguy/SQLiteInfoSchema/issues/52) covers retiring the unprefixed registrations in the proposed v0.6.0 release.

The selected pass covers the SQL rename and its consumers. Brief approval covers the remaining design documents through FDOCS-008. The next boundary is final package review.
