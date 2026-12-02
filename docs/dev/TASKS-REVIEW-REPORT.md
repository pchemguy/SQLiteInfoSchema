# Implementation task-list conformance review

## Current gate

**Ready.** The current [TASKS.md](TASKS.md) incorporates Phase 8. Revision 5 records the checks against the [phase evidence](features/004_3359bce-information-schema-activation/PHASE-REPORT.md).

## Original preparation gate

**Ready for human review.** [TASKS.md](TASKS.md), Git blob `1207f072a93e558383b11182dc8c3e34d3e3f9e6`, covers the accepted four phases and twelve milestones. Its 28 unchecked tasks comprise 23 delivery tasks, one standalone milestone review, and four phase reviews. Both findings from the initial draft are resolved. The [contributor guidance](../../AGENTS.md), blob `9da5ff6b2ba9c544e00f81bcd4eccfe66c9e9e1a`, points to the task list and the Linux pytest setup. The maintainer's decision on the task list is pending.

The following governing files were verified at the [published layout acceptance](https://github.com/pchemguy/SQLiteInfoSchema/commit/a1748872f9506152520b138d93f3fbe2d079c01b).

| Document | Git blob |
| --- | --- |
| [Project brief](PROJECT.md) | `89aedf5bace992ea60e703eca451eac7cdaeb716` |
| [Architecture](ARCHITECTURE.md) | `f0818ec04d8fbff4893ce9026d2aafc0736891b6` |
| [Component decomposition and C model](DECOMPOSITION.md) | `a0da40f4680076072e50f60d338c6a6c75c24d26` |
| [Specification](SPEC.md) | `0a3f617c68818c3c446afdf9a2a36b6bacbc7654` |
| [Reference queries](spec/shortcuts.md) | `83e857e632a82f9fcf12b15591ec9df563cbeb95` |
| [Specification review](SPEC-REVIEW-REPORT.md) | `86ed7a1e6363b7497982fb720344f677dbab2333` |
| [Delivery plan](PLAN.md) | `ffe7836ed96a9c02a7d29be8357b4096045ae806` |
| [Repository layout](layout.md) | `e627e21cc9cd33df952593db8aa0dfbe4e8679f2` |
| [Combined plan and layout review](PLAN-REVIEW-REPORT.md) | `bdb83ce21fe2e4f12371911c9298b5c5717f8111` |

## Initial review

On 30 November 2026 the task-list author reviewed the initial draft, blob `6720de03e7aea37e4b33782a3ac4beb3c065cc81`, against the accepted milestone exits, SQL contracts, C interfaces, and test locations. The delivery counts below exclude dedicated review tasks. A folded exit assigns the full milestone review, tests, repairs, report, and handoff to its last delivery task.

| Milestone | Delivery tasks | Review assignment | Scope assessment |
| --- | ---: | --- | --- |
| 1.1 | 3 | Folded into T-003 | Staging, the working SQL module, and its reproducible shell example each have observable exits. Only one shortcut is required. |
| 1.2 | 4 | T-008, standalone | Verifying the Python library, exercising public SQL, checking statement ownership, and injecting failures require distinct evidence. The phase has two delivery milestones. |
| 2.1 | 2 | Folded into T-011 | One native list and its attach/detach lifecycle form a useful two-task increment. More tasks would divide the same fixture. |
| 2.2 | 3 | Folded into T-014 | Native inventories, module registration during introspection, and an interior registration failure have separate checks. Five names are available for that failure test. |
| 2.3 | 2 | Folded into T-016 | The running binary supplies real options. Controlled rows exercise suffix cases that its compiler flags might omit. Both checks concern one transformation. |
| 3.1 | 3 | Folded into T-020 | The table predicate, transaction-visible views, and stable cursor positions have distinct SQL-level checks in the same catalog fixture. |
| 3.2 | 3 | Folded into T-023 | Index NULLs, trigger DDL, and denial/recovery cover distinct behavior while sharing the main-schema fixture. |
| 4.1 | 3 | Folded into T-027 | The complete summary arrives in T-025. T-026 and T-027 verify connection settings, inventory counts, and predicate agreement. This is the phase's single delivery milestone. |

The dedicated phase review milestones 1.3, 2.4, 3.3, and 4.2 contain T-009, T-017, T-024, and T-028 respectively. The last also owns the final implementation report and outstanding findings.

| Finding | Initial observation | Disposition |
| --- | --- | --- |
| Q-01 | The phase review task titles suggested integrating the branch during the review. That could move the target before the review issue and its milestone had closed. | Resolved in Revision 1. |
| Q-02 | T-003 verified schema integrity for the first shortcut, but T-028's final two-connection check did not explicitly verify the absence of main and temporary catalog rows for all eleven registrations. | Resolved in Revision 1. |

## Revision 1

The corrected task list distinguishes the review of the combined phase build from subsequent merge and verification. Each phase review depends on every delivery milestone's exit and closure. T-028 now checks all eleven module names, both catalogs, and all sixteen statistics through the full specification run. Checking the revised list against the lifecycle and SQL acceptance conditions resolved Q-01 and Q-02.

The review matched all phase and milestone names with PLAN, checked the four-space checklist hierarchy, and verified that every task prerequisite exists earlier in the list. It matched all eleven reference names to their implementation tasks, verified the sixteen consecutive statistic ordinals, and checked the cumulative review boundaries. All twelve milestone or phase report paths and the final implementation report have one assigned task each. Existing document links resolved.

T-001 and T-004 distinguish integrating the current checkout's C source from verifying Python's loaded SQLite. The upstream `full` preset enables project hooks. Its supplied hooks cover ICUex, PBLOB, and RegexpMatches. A local hook supplies `infoschema.c` and `INFOSCHEMA` to `add_source`. The Conda wrapper installs the built library in its prefix and compares the file mapped by a fresh Python process with the build output. The environment manifest includes pytest. [GCC harness at the reviewed revision](https://github.com/pchemguy/SQLite-ICU-MinGW/tree/16992ef590ca2d45bab7224b225fa5c54ada877d/Current/GCC)

Bash syntax checks, the wrapper's help command, and the builder's preset checks passed. The upstream source-registration helper accepted this checkout's C path and produced the expected filename and macro. Both Tcl staging helpers matched the project's Git blobs. These checks establish the setup instructions. Provisioning a suitable prefix and running pytest against working shortcuts belong to T-004.

## Revision 2. Stored-schema reflection

T-029 through T-031 follow the 28 earlier tasks. Each task has one active owner and retained execution evidence. The two phase milestones map to the published issues and reports. Verified [TASKS.md](TASKS.md) at blob `c47974c02a67d1545611047f45967e06a742b495`. [Campaign evidence](features/001_335f2a9-innocuous-vtables/README.md)

## Revision 3. Prefixed SQL names

The main checklist owns the three new global IDs T-032 through T-034. The two delivery tasks and one phase-review task match the published issues and milestones. Earlier completed tasks retain their original checks. Reviewed the evidence, report links and unique ownership after archiving the feature checklist. Reviewed [TASKS.md](TASKS.md) at blob `09fdb176f3d5b06ce7cc468d57c6e04c063c9a1d`. [Campaign evidence](features/002_c0633ee-is-vtable-prefix/README.md)

After the three issues and both native milestones closed, reconciled the two parent checkboxes. All 34 task IDs and their evidence are identical to the reviewed list. The final checklist blob is `36f89db85f5b35e8b21a68f7de42e6a5cf54e26e`.

## Revision 4. Main schema catalog

Checked unique T-001 through T-037 and the unchanged order of the preceding tasks. Phase 7 has two delivery tasks and one phase review with their original prerequisites. The main checklist owns execution and the archived checklist records campaign history. Both platforms, release inputs and tracking are assigned to their verified tasks. Reviewed [TASKS.md](TASKS.md) at blob `79d1b894ccfa8caa10967faa08bc74e68a25168f`. [Campaign evidence](features/003_47cded7-main-sqlite-schema/README.md)

After verified closure of all three issues and both Phase 7 milestones, reconciled the two remaining parent checkboxes. All task evidence is identical to the reviewed list. The final checklist blob is `2775587f5f1f77c7f87e7b908c4455e5fc7a13b5`.

## Revision 5. Information schema activation

Checked the ordered set of project tasks from T-001 through T-040, the Phase 8 dependencies, report ownership and retained historical checklists. Verified the selected build variants, both pytest roots and release materials. Reviewed [TASKS.md](TASKS.md) at blob `107f8fa5228a64d6c43f193608fa6404e236caf4`. [Campaign evidence](features/004_3359bce-information-schema-activation/README.md)

After verified closure of all three issues and both Phase 8 milestones, checked the remaining parent rows. All task evidence is identical to the reviewed list. The final checklist blob is `0ee86c7870960100ef1a67f6d2af3c58af22cd55`.
