# Documentation package review

**Ready for implementation range selection after integration.** The approved documents specify eleven built-in, read-only SQLite shortcuts and assign their delivery to 28 tasks. The native reference SQL and the dispatcher staging checks passed. One correction brings the architecture's rescan description into agreement with the accepted specification.

## Reviewed state

The [task-list acceptance commit](https://github.com/pchemguy/SQLiteInfoSchema/commit/80f6bfc213a381fc36b7c4c0e1beaeb7ef08b73b) identifies the reviewed brief, architecture, decomposition, specification and SQL reference, plan, layout, tasks, their three conformance reports, and the preparation and contributor records. The one product-document change during this review is identified below. The [preparation record](DOCS_PREPARATION.md) retains the individual approvals and reviewed Git blobs.

Git history confirmed that each of the first eight preparation tasks closed in its owning commit. The four existing instruction and disclosure files retained their original contents at initialization. The preparation checklist still matches its repository template apart from completion marks. GitHub readback matched all nine issue definitions and their native milestone. Issues #1 through #8 were closed as completed before this review. [Preparation checklist](DOCS_TASKS.md) · [Documentation milestone](https://github.com/pchemguy/SQLiteInfoSchema/milestone/1)

## Coverage from specification to tasks

| Phase and tasks | Contract and verification |
| --- | --- |
| 1. Function discovery, T-001–T-009 | The build stages this checkout's `src/infoschema.c`. The dispatcher calls `sqlite3InfoschemaInit`, and `infoschemaInit` owns registration. The first shell query is in T-002. T-004 verifies the library loaded by Python. Subsequent tasks exercise independent cursors, rescan, early close, registration errors, and query failures. |
| 2. Connection and build inventories, T-010–T-017 | Five more shortcuts cover attachments, collations, modules, PRAGMAs, and build options. The tests distinguish per-connection results, measure the module registry at a fixed state, and split options at the first equals sign. |
| 3. Main-schema objects, T-018–T-024 | Four listings exercise the main catalog with shadowing objects in other schemas, uncommitted changes, rollback, stored DDL, and an automatic index with SQL NULL. The same predicates feed Phase 4. |
| 4. Database statistics, T-025–T-028 | One definition exposes all sixteen statistics. The final task checks the complete surface on two connections, preserves the mixed value types, and owns the final implementation report. |

All four phase names and twelve milestone names agree with the plan. Each of the 28 task IDs occurs once in the checklist, belongs to one milestone, and depends only on earlier tasks. All 27 preceding tasks reach T-028 through its dependencies. The eight delivery milestones have 23 delivery tasks in total. Milestone 1.2 has the sole standalone delivery-milestone review. Four phase reviews bring the total to 28. The twelve milestone or phase reports and the final implementation report each have one owner. Links to current project files resolved. [Plan](PLAN.md) · [Layout](layout.md) · [Task list](TASKS.md)

## Checks performed

- Ran all eleven [reference queries](spec/shortcuts.md) with Python's `sqlite3` and SQLite 3.53.1. Compared column order, rows, sort keys, and multiplicities with native PRAGMAs or independent catalog reads. Checked declarations on the five source PRAGMA tables and on views of the catalog and computed projections.
- Exercised an empty main database and a populated file-backed main database through two connections. Temporary and attached objects, two arities of a connection-local function, a local collation, distinct main/attached settings, and savepoint rollback produced the specified results. The populated catalog counts were two tables, one view, two indexes, and one trigger. An automatic index preserved SQL NULL.
- Compared each of the sixteen statistics against an independently obtained value, in the specified order. Three values were text and thirteen were integers. Six controlled compile options covered bare flags, empty suffixes, embedded quotes, and further equals signs. Denying a catalog read produced `SQLITE_AUTH`, and restoring access allowed the next read.
- Ran the repository's Tcl patcher and bundler on a disposable copy of the current C template. GCC preprocessing produced one declaration and one dispatcher call to `sqlite3InfoschemaInit` with `SQLITE_ENABLE_INFOSCHEMA` enabled, and zero references with it disabled. Checked the existing MSVC hook discovery, pytest configuration, and the Linux instructions for testing this checkout through the verified Conda prefix. [Build and test ownership](layout.md#build-inputs-and-outputs) · [GCC/Conda protocol](https://github.com/pchemguy/SQLite-ICU-MinGW/tree/16992ef590ca2d45bab7224b225fa5c54ada877d/Current/GCC)

## Correction and evidence limits

**QC-01, resolved.** The architecture allowed resetting a cursor's backing statement during rescan. The accepted decomposition and specification already require finalizing it before preparing its replacement. The [architecture](ARCHITECTURE.md#query-execution-and-ownership) now states that sequence. Its Git blob changed from `f0818ec04d8fbff4893ce9026d2aafc0736891b6` to `2a0d205597954d94a0d725a56aec7e4468b02fd6`. Rechecking the callback contract, milestone 1.2 and T-006 confirmed that they require the same ordering. The earlier review reports identify the versions presented for approval. [Decomposition](DECOMPOSITION.md#sqlite-callback-interfaces) · [Specification](SPEC.md#cursor-lifetime-and-errors)

The C initializer is still a stub. End-to-end checks of the registered shortcuts, native fault injection, the Windows binaries, and pytest against the custom library belong to implementation. The maintainer's next decision is the implementation range. Its first eligible phase requires verified GitHub tracking before work begins.
