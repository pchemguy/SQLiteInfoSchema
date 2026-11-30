# Delivery plan conformance review

## Current gate

**Ready for human review of the delivery strategy.** [PLAN.md](PLAN.md), Git blob `ffe7836ed96a9c02a7d29be8357b4096045ae806`, covers the eleven shortcuts in four cumulative phases. Both review findings are resolved. The maintainer's decision on the strategy is pending. Physical layout and the combined plan/layout assessment follow that decision and precede the executable task list.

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
