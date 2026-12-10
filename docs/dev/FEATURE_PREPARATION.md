# SQLite binary path preparation

## Identity and request

- Campaign `011_a05e84f` starts at [main, a05e84f](https://github.com/pchemguy/SQLiteInfoSchema/commit/a05e84f45e3698f84db48eae2edbba8df6933396). The preparation branch is `design-docs/011_a05e84f-sqlite-path`, targeting `main`. The intended implementation branch is `feature/011_a05e84f-sqlite-path` from the integrated preparation on `main`.
- The maintainer requested the SQLite binary path for the current connection through an innocuous `infoschema_sqlite_path()` function and a second `sqlite_path` measurement in `infoschema_stats`. Use the existing environment blocks and conditionally compile the additional SQL. The maintainer explicitly excluded the Linux process executable fallback. The earlier suggested name `sqlite_binary_path` is superseded by `sqlite_path`.
- [Project](PROJECT.md), [architecture](ARCHITECTURE.md), [interfaces](DECOMPOSITION.md), [behavior](SPEC.md), [plan](PLAN.md), [tasks](TASKS.md) and [layout](layout.md) remain the accepted baseline. The change affects [infoschema.c](../../src/infoschema.c), the [inventory tests](../../infoschema/tests/test_inventories.py), [SQL surface checks](../../infoschema/tests/test_sql_surface.py) and [README](../../README.md).

## Scope and decisions

- Interactive, single pass, strict scope. The current request opens this feature through the first brief review. Later design and implementation await the applicable decisions. Existing automatic activation, naming, environment formatting and all other measurements retain their behavior.
- The maintainer's project tracking policy applies. [Milestone 11](https://github.com/pchemguy/SQLiteInfoSchema/milestone/11) and the nine campaign-qualified issues #37 through #45 were read back before branch creation. Each issue matched its title, complete task brief, scope and stage markers, and native milestone association. Product phase tracking is separate.
- [Preparation tasks](FEATURE_DOCS_TASKS.md) own stage completion. The original manual provenance scaffold is present under [docs/ai-logs](../ai-logs/).

## Stage evidence

- [FDOCS-001](https://github.com/pchemguy/SQLiteInfoSchema/issues/37) verified the published baseline and creation parent, assigned the next campaign identity, confirmed that no other live feature documents occupy these paths, and established the preparation branch and [handoff](HANDOFF.md).
- FDOCS-002 is next. Prepare the feature brief and pause for its review. FDOCS-003 through FDOCS-009 are pending.
