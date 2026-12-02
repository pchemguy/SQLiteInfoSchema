# Delivery plan conformance review

## Current gate

**Ready.** The current [PLAN.md](PLAN.md) incorporates Phase 8. Revision 6 records the checks against the [phase evidence](features/004_3359bce-information-schema-activation/PHASE-REPORT.md).

## Original preparation gate

**Ready for human review of the repository layout.** The [delivery plan](PLAN.md), Git blob `ffe7836ed96a9c02a7d29be8357b4096045ae806`, was accepted on 30 November 2026. The [layout](layout.md), Git blob `e627e21cc9cd33df952593db8aa0dfbe4e8679f2`, assigns source, integration, tests, outputs, and documentation for its four phases. The combined assessment is in Revision 2. All findings are resolved. Preparing the executable task list requires the maintainer's layout decision.

The following governing documents were verified at the [published specification acceptance](https://github.com/pchemguy/SQLiteInfoSchema/commit/b3ed60c812b7042f2456751cfbbcb8e9fcfb73c9).

| Governing artifact | Git blob |
| --- | --- |
| [Project brief](PROJECT.md) | `89aedf5bace992ea60e703eca451eac7cdaeb716` |
| [Architecture](ARCHITECTURE.md) | `f0818ec04d8fbff4893ce9026d2aafc0736891b6` |
| [Decomposition and inline model/API design](DECOMPOSITION.md) | `a0da40f4680076072e50f60d338c6a6c75c24d26` |
| [Specification](SPEC.md) | `0a3f617c68818c3c446afdf9a2a36b6bacbc7654` |
| [Shortcut reference SQL](spec/shortcuts.md) | `83e857e632a82f9fcf12b15591ec9df563cbeb95` |
| [Specification conformance review](SPEC-REVIEW-REPORT.md) | `86ed7a1e6363b7497982fb720344f677dbab2333` |

## Initial review

On 30 November 2026 the plan author compared the initial draft, blob `cfa2c4ab85ed3fd1c29dafa1439e32ba8ecbab8e`, with the accepted SQL, lifetime, and error contracts. Repository inspection confirmed the C initializer delegates as specified, the MSVC harness enumerates extension hooks, and the Tcl generator emits a feature-guarded dispatcher call. The initializer body is still a stub. The shell, application, and fault checks below are implementation exits.

| Phase | Delivery milestones | Separate phase review | Scope and count assessment |
| --- | --- | --- | --- |
| 1 | 2 | 1.3 | A single function inventory is already useful in the shell. The application milestone establishes that results and cursor state belong to the caller's connection. Splitting out scaffolding would delay the first demonstrable query. |
| 2 | 3 | 2.4 | Attachments, registration inventories, and compile options have distinct sources and observable changes. Each builds on the same working scan. This phase can be exercised with an empty main schema. |
| 3 | 2 | 3.3 | Tables and views establish transaction visibility and main-schema selection. Indexes and triggers extend that fixture to test ownership, ordering, and NULL DDL. Separate milestones for each object type would repeat the same integration work. |
| 4 | 1 | 4.2 | The sixteen rows are one public query result. An intermediate subset would give consumers an incomplete table. Full cross-shortcut verification belongs to the final phase review. |

| Accepted obligation | Planned delivery and observable evidence |
| --- | --- |
| Built-in initialization and module ownership | 1.1 exercises the generated dispatcher and the sole registration site. 1.2 and 2.2 exercise failure propagation, including stopping a sequence of registrations. Phase reviews use fresh connections and verify the actual custom build. |
| SQL interface and cursor lifetime | 1.1–1.3 cover untyped columns, overloads and ties, filtering and sorting, read-only use, name collisions, cleanup, and independent cursors. 3.1 adds empty results, stable scan positions under filtering, and a self-join. 3.2 verifies recovery after denying a catalog read. |
| Connection and compile-time inventories | 2.1–2.3 compare all five added shortcuts to their sources, including attach/detach, fixed module-registration state, and the suffix after the first equals sign. |
| Main catalog and counts | 3.1–3.3 check all four listings against the main catalog with temporary and attached objects present, including rollback and NULL index SQL. 4.1 exercises the shared predicates and main-only settings against the same fixture. |
| Complete SQL surface | 4.1 compares the exact sixteen keys, order, data, and storage classes. 4.2 exercises all eleven names together and verifies the shell and application examples. Each earlier phase integrates and retests the names already delivered. |

| Finding | Location and consequence | Disposition |
| --- | --- | --- |
| P-01 | Initial milestone 2.1 called for failure at an intermediate registration. Only two names existed at that exit, so a test could not observe both an earlier success and a later skipped call. | Resolved in Revision 1. |
| P-02 | Initial milestone 1.2 covered independent cursors and cleanup, but did not say how to distinguish restarting an existing cursor from opening a new one. This left the restart contract without a direct check at the first application milestone. | Resolved in Revision 1. |

## Revision 1

The plan author moved P-01's intermediate failure check to 2.2. Its five delivered names permit earlier, failing, and later registrations in the same execution. For P-02, 1.2 now requires observing release of the preceding statement and numbering from one on the restarted cursor. The same exit identifies `SQLITE_NOMEM` and preservation of the original failure code. Both changes fit the existing milestones.

A structural check on the revised plan matched each shortcut name exactly once to its reference heading, checked the sixteen consecutive reference ordinals, resolved the plan's local links, and verified consecutive milestone numbering and one final review per phase. The cumulative shortcut totals were 1, 6, 10, and 11. Inspection of 1.2 and 2.2 against the accepted decomposition and SPEC confirmed both corrected exit conditions. No strategy findings remain open.

## Revision 2. Combined plan and layout review

On 30 November 2026 the layout author reviewed the plan and its governing inputs at the [published plan acceptance](https://github.com/pchemguy/SQLiteInfoSchema/commit/a3396b658ac9fd62e22ddbcf48d2434c11f2e20f). The strategy review at that commit is blob `7e4d2afb655e8a23123fedbc311da1a93a478819`. The initial layout draft was blob `881dabd55af72b8e442c862b575fdff70bf65dca`. The reviewed layout is identified above, and the accompanying [contributor navigation](../../AGENTS.md) is blob `4b131cf001fef3dd6f312ab87f2901bf6dabfd53`.

| Plan and contract | Physical owner and evidence |
| --- | --- |
| 1.1–1.3 built-in registration and shared scans | The existing C template owns both initializers, all registration calls, the table definitions, and the module callbacks. The project preset selects the build and the proposed root hook contributes the staged C source. The MSVC driver owns dispatcher inclusion and binary collection. The pytest suite owns connection identity, cursor and failure checks, with private C fixtures where needed. |
| 2.1–2.3 database, registry, and build inventories | Each name adds a definition to the shared C source. Connection-local setup and the fixed-registry comparisons belong with the SQL tests. The independent native queries are in the specification's reference document. |
| 3.1–3.2 main-schema listings and 4.1 statistics | The four listing predicates and their use in `stats` share one source owner. The same pytest directory covers the main/temp/attached fixture, transaction changes, index NULLs, and the sixteen ordered measurements. The README owns the user examples verified at the phase exits. |
| Milestone and phase reviews | All eleven reference names and sixteen ordinals were accounted for again. The phase counts remain 2, 3, 2, and 1 delivery milestones, each followed by one review. The layout supports the accepted milestone boundaries and introduces no new delivery task. |

**L-01, resolved.** The initial layout identified Windows build outputs but omitted an owner for verifying the same built-in integration on a host without MSVC, an explicit route in the accepted plan. The revised layout locates any reusable verification driver in `tools/` and its generated files in a disposable build directory. It identifies the tracked C input, compile define, and generated dispatcher shared by both routes. It also distinguishes the preset's selection, the hook's compiler inputs, and pytest's temporary files.

Both repository Tcl helpers ran in a disposable directory against a copy of `src/infoschema.c`. Preprocessing the generated `misc_ext_init.c` showed exactly one Info Schema declaration and call with `SQLITE_ENABLE_INFOSCHEMA` enabled and neither with it disabled. The tracked source retained its original bytes. Inspection verified the driver's root hook discovery, staging directory, and shell and DLL collection paths. Parsing `infoschema/pytest.ini` confirmed the test directory and filename pattern. Local links in the plan, layout, and contributor navigation resolved. These checks establish placement and staging with the existing template. The custom shell, runtime shortcuts, and pytest suite are implementation checks.

## Revision 3. Stored-schema reflection

The plan and layout assign phase 5 one delivery milestone and a single-task phase review. The phase includes the shared constructor, stored SQL consumers, main-document incorporation and source release. Verified [PLAN.md](PLAN.md) at blob `4cda7401210140a528c4ecbb75446c191ac53f8f`. [Campaign evidence](features/001_335f2a9-innocuous-vtables/README.md)

## Revision 4. Prefixed SQL names

Phase 6 follows the completed five phases, records the single rename and migration milestone and a dedicated phase review, and preserves earlier phase evidence. The allocated source and consumer paths match the tested tree. The layout blob is `b6e19c998f199e7022b18fd0c614a0e74266106c`. Reviewed [PLAN.md](PLAN.md) at blob `bf9a0615749d2bf77811d6b87b1dabf8977f296b`. [Campaign evidence](features/002_c0633ee-is-vtable-prefix/README.md)

## Revision 5. Main schema catalog

The phase follows completed Phase 6. The delivery milestone owns the catalog and its consumers, and the final milestone owns both platforms, integration and the release. The layout assigns each change to its tested owner. The reviewed layout blob is `fa5cfd46502d2afb0870a3e47e49fa7d712a3b3a`. Reviewed [PLAN.md](PLAN.md) at blob `0c9857987675db1e29b2d84b3a67adfc852cf689`. [Campaign evidence](features/003_47cded7-main-sqlite-schema/README.md)

## Revision 6. Information schema activation

The delivered Phase 8 follows Phase 7 and matches the planned delivery and review milestones. The source, build, test, documentation and release ownership matches the current layout. Reviewed [PLAN.md](PLAN.md) at blob `a3db1cfb55c49a0c41fbaa0e764bc8ff448c00a6`. [Campaign evidence](features/004_3359bce-information-schema-activation/README.md)
