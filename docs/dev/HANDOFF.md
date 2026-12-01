# SQLite Info Schema feature handoff

The maintainer approved the [eleven-name map](FEATURE.md) and retirement of the old registrations in v0.6.0. Campaign `002_c0633ee` has completed its documentation pass through FDOCS-008 on `design-docs/002_c0633ee-is-vtable-prefix`. The branch targets `main` and starts at [v0.5.0](https://github.com/pchemguy/SQLiteInfoSchema/releases/tag/v0.5.0), commit `c0633ee54be6dfe1e7525cbe272628e3d20b2fc2`.

| Document | Reviewed outcome |
| --- | --- |
| [Feature specification](FEATURE-SPEC.md) | Public registration, native query results, ordinary name resolution, stored and attached SQL, and application-managed upgrades. |
| [Phase 6 plan and layout](FEATURE-PLAN.md) | One delivery milestone for the public rename and migration, then a dedicated phase review and v0.6.0 release from integrated source. |
| [Implementation tasks](FEATURE-TASKS.md) | T-032 updates production names and existing consumers together. T-033 exercises old-name retirement and upgrades. T-034 owns phase review and release preparation. |

The [preparation record](FEATURE_PREPARATION.md) and [documentation checklist](FEATURE_DOCS_TASKS.md) record the accepted stages. The next decision is whether to run [FDOCS-009, final package review](https://github.com/pchemguy/SQLiteInfoSchema/issues/59), the remaining stage of [documentation milestone 17](https://github.com/pchemguy/SQLiteInfoSchema/milestone/17).

After package acceptance, the preparation branch can be integrated. Implementation starts from its verified merge on `feature/002_c0633ee-is-vtable-prefix` once authorized and Phase 6 tracking has been established. The released version is v0.5.0.
