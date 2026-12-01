# SQLite Info Schema feature handoff

The maintainer approved the [main catalog brief](FEATURE.md) and selected autodoc for campaign `003_47cded7`. The documentation pass through FDOCS-008 is complete on `design-docs/003_47cded7-main-sqlite-schema`. The [preparation record](FEATURE_PREPARATION.md) and [documentation checklist](FEATURE_DOCS_TASKS.md) record the individual decisions and technical checks.

The proposed table is `main_sqlite_schema`, first in Info Schema registration. Its first visible column is the native catalog rowid. The [SQL contract](FEATURE-SPEC.md) gives the exact query, and the [component design](FEATURE_DECOMPOSITION.md) explains how the existing shared cursor exposes it. The [Phase 7 plan](FEATURE-PLAN.md) and [product tasks T-035 through T-037](FEATURE-TASKS.md) target v0.7.0 after implementation and verified integration.

The next maintainer decision is whether to run [final documentation package review #71](https://github.com/pchemguy/SQLiteInfoSchema/issues/71). The [preparation milestone](https://github.com/pchemguy/SQLiteInfoSchema/milestone/20) remains open at that checkpoint. The current release is [v0.6.0](https://github.com/pchemguy/SQLiteInfoSchema/releases/tag/v0.6.0).
