# Revision plan to remove the system-object visibility option

## Campaign and scope

- Campaign `030_c0f54a1` branches from `main` at `c0f54a1c1e5cfe07f3d6707bb360ee4296cfc129`, the source of v0.19.0.
- Working branch `revision/030_c0f54a1-remove-hide-system` targets `main`.
- The maintainer reported a crash in the current version and requested removal of `hide_system`. Restore the table and index filter from before feature 029. The crash trigger and cause are unconfirmed.
- Restore the three `isa()` arities with zero, one, or two arguments. Remove the third argument, live filter state, and code used only to propagate that state. An invocation with a third argument receives SQLite's wrong-number-of-arguments error.
- The companion's `"~tables"` and `"~indexes"` helpers and their public views always exclude names matching `GLOB 'sqlite_*'`. Keep the tilde helper names, schema argument behavior, and helper-backed stats introduced independently of the filter. Stats table and index counts follow the restored filter by counting the helpers.

## Authoritative project updates

| Document | Planned change |
| --- | --- |
| [Specification](../../SPEC.md) | Restore the three activation arities and the fixed table and index filter, and record stats parity with the filtered helpers. |
| [Architecture](../../ARCHITECTURE.md) and [decomposition](../../DECOMPOSITION.md) | Update registration, activation state, and catalog query ownership. |
| [Delivery plan](../../PLAN.md), [task list](../../TASKS.md), [reference SQL](../../spec/shortcuts.md), and [README](../../../../README.md) | Restore the fixed-filter expectations and remove live-visibility instructions from the current product documents and checks. |

## Ordered revisions

| Action | Outcome and targets | Verification |
| --- | --- | --- |
| V-001 | Establish a pre-change crash baseline from v0.19.0. Exercise connection startup, manual activation, repeated activation, and stats reads using the available custom SQLite builds. | Record the exact command, runtime, and observed outcome for each relevant check. Keep any platform-specific reproduction limits in the revision report. |
| V-002 | Remove the third argument and live state from [the C source](../../../../src/infoschema.c), restore the fixed predicates, and reconcile the associated tests and current docs. Preserve the attachment identity needed by helper-backed stats. | Verify rejection of a third argument, preservation of repeated activation and detachment behavior, and permanent exclusion of system names from table and index rows and counts. Check that a user object such as `sqliteXdemo` is still included. |
| V-003 | Rebuild, recheck, and record the revised candidate. | Rerun the crash baseline and full pytest suite, including both trust settings, schema overrides, native failure probes, and startup-enabled and startup-omitted builds where available. Confirm that stats counts equal the helpers in `main` and an attached schema. Record any crash that remains unresolved. |

## Execution and stopping point

This opening publishes the plan and handoff for review. After implementation authorization, publish each verified action and its evidence. Integrate the completed candidate into `main` after verification of the full scope.
