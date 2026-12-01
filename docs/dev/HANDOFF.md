# SQLite Info Schema feature handoff

The maintainer opened campaign `001_335f2a9` for the `SQLITE_VTAB_INNOCUOUS` declaration on every Info Schema virtual table. Development of the released SQL shortcuts is recorded in the [v0.4.1 handoff](https://github.com/pchemguy/SQLiteInfoSchema/blob/335f2a93aba9a309a2acec4763b18ae8ea272d7e/docs/dev/HANDOFF.md).

## Preparation checkpoint

- The preparation branch `design-docs/001_335f2a9-innocuous-vtables` starts from `main` at `335f2a93aba9a309a2acec4763b18ae8ea272d7e` and targets `main`.
- [Feature preparation](FEATURE_PREPARATION.md) records the source baseline, mode, decisions and [GitHub milestone](https://github.com/pchemguy/SQLiteInfoSchema/milestone/14). The [preparation task list](FEATURE_DOCS_TASKS.md) tracks all nine stages.
- [FDOCS-001](https://github.com/pchemguy/SQLiteInfoSchema/issues/39) is complete. The [feature brief](FEATURE.md), Git blob `1dfc6005d4dc1953fde6af427f6ea866dfbfbe00`, is ready for the maintainer’s first review in [FDOCS-002](https://github.com/pchemguy/SQLiteInfoSchema/issues/40).
- After acceptance, autodoc covers the design, specification, plan, layout and implementation tasks through FDOCS-008. The pass stops before the whole-package review.
