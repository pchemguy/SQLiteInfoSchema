# Task list review

Matched all nine BUILD work items to the six plan milestones. Every dependency precedes its consumer. The named-provider checks can run before activation. Tests depending on an activated companion run after its lifecycle and views are in place.

See the [current package review](DOCS-QC-REPORT.md) and the [prior review record](https://github.com/pchemguy/SQLiteInfoSchema/blob/b4a2127ab6aeae6031b6df0f7fe2e741102d4661/docs/dev/TASKS-REVIEW-REPORT.md).

## Revision 1

**Ready.** Reviewed [TASKS](TASKS.md), blob `5b200f2a6ca7f8ee0673ae532cf3f16145028fd5`, against [PLAN](PLAN.md) as reviewed in [Plan and layout review](PLAN-REVIEW-REPORT.md). The revised checklist assigns T-064 through T-083 in dependency order. The original task IDs and checkoffs remain in their historical Git revision.

| Finding | Impact and correction |
| --- | --- |
| TASKS-01 | The BUILD table was not an executable SDD checklist. Replaced it with phase, milestone, and T-ID checkboxes at indentation levels 0, 4, and 8. |
| TASKS-02 | The previous milestones lacked a report owner and separate phase review. The final delivery task owns each milestone review, exit checks, repairs, report, and handoff. Each phase review milestone contains one review task. |
| TASKS-03 | The replacement plan has no execution records under the new IDs. Checkboxes represent future checklist execution. This review verifies conformance and does not claim that those new tasks ran. |

| Phase | Delivery tasks by milestone | Phase review task | Assessment |
| --- | --- | --- | --- |
| 17 | 17.1 has 3. 17.2 has 2. | T-069 | The named-catalog delivery joins its argument implementation and stored-SQL consumer checks. |
| 18 | 18.1 has 2. 18.2 has 3. | T-075 | Typed listings share a provider and verification path. The inventories group related native sources. |
| 19 | 19.1 has 2. 19.2 has 3. 19.3 has 2. | T-083 | The two statistics tasks separate provider delivery from schema and error checks. The two candidate tasks separate executable consumer checks from packaging. |

All delivery milestones have fewer than four delivery tasks, so milestone review is folded into the final delivery task. The repository's projection draft utility parsed all three phases. It extracted ten milestones and twenty tasks. Dependency, parent, boundary-owner, and link checks passed. Projection was not invoked for these future implementation groups.

## Revision 2

**Ready.** Reviewed [the current TASKS](TASKS.md), blob `debf2ed122e5d14e7f25ba0cdf4a07abd1699708`. The construction sequence starts at Phase 1 and continues through Phase 3. The ten milestone identifiers, prerequisite phase references, and report paths use those phase numbers. The twenty T-IDs, dependencies, and review assignments are preserved. The SDD Manager projection validator passed locally for all three phases. Historical GitHub tracking was outside this documentation correction.

## Revision 3

Ready. Main [tasks](TASKS.md) blob `3606ac03799c43dc2daa2dc7c3c31b3deffdb5ec` reflects four DIRECTONLY arities and the live-filter and stats acceptance checks in the existing activation tasks. The twenty T-IDs, dependencies, and review assignments are preserved. Feature-specific executed work remains in its [historical checklist](features/029_68a8f23-live-hide-system/FEATURE-TASKS.md).

## Revision 4

Ready. Reviewed [TASKS](TASKS.md) at blob `a45f6da6aac71aca53b6256da7ce11ace4772096`. The companion setup and lifecycle tasks cover config DDL, replacement, schema selection, rollback and helper-backed stats. The existing task hierarchy is preserved. See the [feature 031 phase review](features/031_7f9b494-companion-config/PHASE-REPORT.md).
