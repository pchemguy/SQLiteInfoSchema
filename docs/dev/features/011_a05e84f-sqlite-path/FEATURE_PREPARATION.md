# SQLite binary path preparation

## Identity and request

- Campaign `011_a05e84f` starts at [main, a05e84f](https://github.com/pchemguy/SQLiteInfoSchema/commit/a05e84f45e3698f84db48eae2edbba8df6933396). The preparation branch is `design-docs/011_a05e84f-sqlite-path`, targeting `main`. The intended implementation branch is `feature/011_a05e84f-sqlite-path` from the integrated preparation on `main`.
- The maintainer requested the SQLite binary path for the current connection through an innocuous `infoschema_sqlite_path()` function and a second `sqlite_path` measurement in `infoschema_stats`. Use the existing environment blocks and conditionally compile the additional SQL. The maintainer explicitly excluded the Linux process executable fallback. The earlier suggested name `sqlite_binary_path` is superseded by `sqlite_path`.
- [Project](../../PROJECT.md), [architecture](../../ARCHITECTURE.md), [interfaces](../../DECOMPOSITION.md), [behavior](../../SPEC.md), [plan](../../PLAN.md), [tasks](../../TASKS.md) and [layout](../../layout.md) remain the accepted baseline. The change affects [infoschema.c](../../../../src/infoschema.c), the [inventory tests](../../../../infoschema/tests/test_inventories.py), [SQL surface checks](../../../../infoschema/tests/test_sql_surface.py) and [README](../../../../README.md).

## Scope and decisions

- The maintainer approved the brief and explicitly selected a single autodoc pass followed by implementation. Preserve the accepted scope through package review, tracking, implementation, verification and integration. Existing automatic activation, naming, environment formatting and all other measurements retain their behavior.
- The maintainer's project tracking policy applies. [Milestone 11](https://github.com/pchemguy/SQLiteInfoSchema/milestone/11) and the nine campaign-qualified issues #37 through #45 were read back before branch creation. Each issue matched its title, complete task brief, scope and stage markers, and native milestone association. Product phase tracking is separate.
- [Preparation tasks](FEATURE_DOCS_TASKS.md) own stage completion. The original manual provenance scaffold is present under [docs/ai-logs](../../../ai-logs/).

## Stage evidence

- [FDOCS-001](https://github.com/pchemguy/SQLiteInfoSchema/issues/37) verified the published baseline and creation parent, assigned the next campaign identity, confirmed that no other live feature documents occupy these paths, and established the preparation branch and [handoff](../../HANDOFF.md).
- Checked the brief against [the implementation baseline](https://github.com/pchemguy/SQLiteInfoSchema/blob/a05e84f45e3698f84db48eae2edbba8df6933396/src/infoschema.c) and the [standalone reference](../../../ai-logs/reflection/info_schema_fixed_sqlite.sql). The existing comparison checks complete ordered results. The additional row requires a separate assertion and a comparison of the remaining rows. Live function counts must reflect the new registration.
- The SQLite 3.50.4 amalgamation passes the address of its static API table to the extension entry point. The extension API macro also stores a shared pointer, so later design must preserve the connection-specific identity and account for failed initialization. Account for feature-test macros before system headers and any platform linker requirements. [Windows module lookup](https://learn.microsoft.com/en-us/windows/win32/api/libloaderapi/nf-libloaderapi-getmodulehandleexw) · [Windows filename](https://learn.microsoft.com/en-us/windows/win32/api/libloaderapi/nf-libloaderapi-getmodulefilenamew) · [dladdr](https://man7.org/linux/man-pages/man3/dladdr.3.html) · [SQLite function flags](https://www.sqlite.org/c3ref/c_deterministic.html)
- FDOCS-002 The maintainer approved the [reviewed brief](https://github.com/pchemguy/SQLiteInfoSchema/blob/b2989b252bebf6b085322930f498e7effb96f6c9/docs/dev/FEATURE.md), including registration during initialization and a NULL result when the loader cannot identify the image. The [accepted text](FEATURE.md) removes proposal labels.
- FDOCS-003 Reviewed the [architecture](FEATURE_ARCHITECTURE.md) against both entry points, schema trust and failed registration. The connection owns the association with its engine. A fresh activation does not replace it.
- FDOCS-004 [Component review](FEATURE_DECOMPOSITION.md) checked the scalar signature, platform guards, ownership of returned text, failed initialization and the stats consumer. No new virtual table or state model is needed.
- FDOCS-005 [Contract review](FEATURE-SPEC-REVIEW.md) passed for the [specification](FEATURE-SPEC.md), including disabled builds, a missing path and a direct call without an attached schema.
- FDOCS-006 The [delivery plan](FEATURE-PLAN.md) keeps both SQL interfaces in one milestone and reserves cumulative checks and incorporation for the phase review.
- FDOCS-007 Reuse [layout.md](../../layout.md). The [combined review](FEATURE-PLAN-REVIEW.md) confirms existing locations for all changed code, tests and guidance.
- FDOCS-008 [Task review](FEATURE-TASKS-REVIEW.md) passed. [T-008 and T-009](FEATURE-TASKS.md) follow the last incorporated task and cover the agreed scope.
- FDOCS-009 The [package review](FEATURE-QC-REPORT.md) passed. Publish and verify preparation integration before closing milestone 11 and activating implementation.
