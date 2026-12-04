# Current design package review

Campaign 023 reviewed the active design against the production definitions, scan and activation paths, build hooks, and maintained verification suite. The [baseline review and revision plan](features/023_b4a2127-current-design-docs/FEATURE-PLAN.md) records the first-pass findings.

The second review matched the twelve view, backing-table, and selector rows to the implementation and executable reference. It checked the different creation and query defaults, provider declarations, native and view ordering, statistics keys, activation ownership, and callback resource ownership. The review found two sequencing and reference gaps. The consolidated native probes depend on inventory providers or an activated companion, so PLAN and TASKS place them after complete companion integration. The independent database view query now orders by sequence explicitly.

PLAN and TASKS agree on three phases, six milestones, and nine work items. The prerequisite chain moves from the built-in module through catalogs, inventories, statistics and activation to cross-interface checks and release. Source and test links resolve. The earlier plan and checklist are available from the campaign archive at their original revision.

All 162 pytest tests passed in each of four runs against the custom Linux SQLite 3.55.0 library. Both the repository root and `infoschema/` were tested with automatic startup and with `SQLITE_OMIT_INFOSCHEMA_AUTOACTIVATE`. The current brief and specification SQL examples and an eponymous catalog read from a persistent trigger with `trusted_schema=OFF` passed in both shells. Native Windows execution was outside this run.

The release candidate contains `infoschema.c` and `infoschema.c.sha256`. The filename checker passed all 38 contract vectors and accepted the two candidate names. The staged source and checksum match the preceding release byte for byte. The campaign changes only Markdown and release version metadata.

## PLAN and TASKS conformance correction

The [revised plan review](PLAN-REVIEW-REPORT.md#revision-1) and [task review](TASKS-REVIEW-REPORT.md#revision-1) supersede the sequence and work-item counts recorded in the earlier campaign review above. The current design has three capability phases with dedicated phase review milestones and an executable nested checklist. The correction is confined to documentation and release version metadata.

## Live system-object visibility and helper-backed stats

The [feature 029 archive](features/029_68a8f23-live-hide-system/README.md) retains the accepted delta. The current specification, design, plan, task requirements, and SQL reference describe the live filter, matching stats counts, and main-schema public views. Adjacent reviews recheck the affected owners. The [phase report](features/029_68a8f23-live-hide-system/PHASE-REPORT.md) records code, runtime, and packaging verification.

## Companion SQL configuration

The [feature 031 phase review](features/031_7f9b494-companion-config/PHASE-REPORT.md) records configuration, catalogue and stats verification. The current design, specification, plan, tasks and reference SQL agree on the default, live SQL updates, schema routing and transaction behavior. The adjacent root reviews record the reconciled inputs.
