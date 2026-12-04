# Feature preparation record

## Identity and request

- Campaign `029_68a8f23` starts from `68a8f23fa88447d11a53b732eed3cf94dabc340b` on `main`.
- Preparation runs on `design-docs/029_68a8f23-live-hide-system` for integration into `main`. The intended implementation branch is `feature/029_68a8f23-live-hide-system` from the published preparation.
- The maintainer requested live system-object visibility through the third `isa()` argument and actual helper counts combined with SQL `UNION ALL`.
- The maintainer clarified that public `stats` always uses `main`, withdrawing the earlier request for live target selection. Direct helpers retain their existing schema arguments.
- The baseline owners are [architecture](ARCHITECTURE.md), [decomposition](DECOMPOSITION.md), [specification](SPEC.md), [delivery plan](PLAN.md), and [tasks](TASKS.md). The [feature documentation checklist](FEATURE_DOCS_TASKS.md) owns preparation checkoffs.

## Current control

- The maintainer directed completion of the documents and implementation. That instruction accepts the presented strategy and authorizes finishing the single pass through FDOCS-009, integrating preparation, and executing the feature phase.
- Tracking is enabled under [repository guidance](../../AGENTS.md). Verified [milestone 51](https://github.com/pchemguy/SQLiteInfoSchema/milestone/51) and the nine qualified issues [#198–#206](https://github.com/pchemguy/SQLiteInfoSchema/milestone/51) against their task markers and milestone associations before repository writes.
- FDOCS-001 through FDOCS-005 are published and their issue closures are verified. The maintainer approved the [feature specification](FEATURE-SPEC.md) and accepted the presented [delivery strategy](FEATURE-PLAN.md) by directing completion of docs and implementation.

## Decisions and applicability

- Request scope is connection-local visibility changes without detaching the companion, including `0` or omission to show system objects and `1` to hide them, and actual SQL counts from the helpers.
- The accepted brief preserves independent named provider behavior and the existing companion stats result contract.
- The maintainer specified that `isa()` has three arguments at most. The first argument names the companion during creation. On an active companion, the schema and prefix have no effect, and `isa()` applies only `hide_system`. Examples for an active companion use empty schema and prefix strings.
- All schema-aware public views use `main`. Inventories and connection-wide stats remain connection-wide. Direct helper arguments still select the effective schema for schema-specific queries. The design composes companion stats over the four local catalog helpers using that effective schema.

## Stage evidence

| Stage | Source and evidence |
| --- | --- |
| FDOCS-001 | Confirmed the published baseline and preparation ownership, and verified the tracking projection. Reused the initialized [manual provenance directory](../ai-logs/AGENTS.md) and its existing `design-docs/ai-logs` branch. The maintainer removed the copied transcript template in `3c6f7c2`. |
| FDOCS-002 | The maintainer accepted brief blob `7e6aa3ee339850387ca678f81ab44ac2ae949a12`. The current [feature brief](FEATURE.md), blob `2ab76b0af75c9009f4e08395e84bbdc515cb4697`, incorporates the later confirmation that schema-aware public views use `main`. |
| FDOCS-003 | Reuse the [main architecture](ARCHITECTURE.md), baseline blob `d3f0918ee3fc7fb4a506d05ead64abb78325ba57`. Registration remains in the existing initializer and companion views still use innocuous local providers. SQLite remains the metadata and authorization authority. The additional activation inputs, connection-local settings, and stats-to-helper SQL are changes within the existing activation and provider components. FDOCS-004 owns their decomposition. |
| FDOCS-004 | The maintainer accepted the [component design](FEATURE_DECOMPOSITION.md) presented at `bad86fa0a7acb2cfbebb81934a05388afaf42cd1`, with the explicit rule that all schema-aware public views use `main`. Blob `d85e3f3f27bd6ff9658c85287f9c8bd44559efcd` incorporates and checks that clarification alongside live visibility, helper overrides, and SQL count composition. |
| FDOCS-005 | [Feature specification](FEATURE-SPEC.md), blob `a25b11dc6c250ce753d02d54d7c6d197b2b36f5d`, presented at `dcead6f80302190aaf833ceab0309643cf74f121`. The [review report](FEATURE-SPEC-REVIEW-REPORT.md) records Ready. The maintainer explicitly accepted this proposal. |
| FDOCS-006 | [Feature delivery strategy](FEATURE-PLAN.md), blob `b5ae1918cd74e93020e83f19df4c7dbdf8c6b6d7`, and its [review report](FEATURE-PLAN-REVIEW-REPORT.md), approved after publication at `5d1aabf5ff5b70b2ad34db5030ec3e1a7476a9f5`. |
| FDOCS-007 | Reused [layout](layout.md), blob `16cd213ebd8525cced8dbeb40c0a314140ca8adf`. Existing source, tests, and reference SQL locations cover the change. The [combined review](FEATURE-PLAN-REVIEW-REPORT.md) is Ready. |
| FDOCS-008 | [Feature tasks](FEATURE-TASKS.md), blob `3dad6715a849b60f9982fb034754c80c8bb544f7`, and [task review](FEATURE-TASKS-REVIEW-REPORT.md). The maintainer's finish-and-implement directive covers this document checkpoint. |
| FDOCS-009 | The [package review](FEATURE-QC-REPORT.md) is Ready against the accepted source set at `447fe515f6dfa777410c92471677bb2e03c2d860`. |

## Pending transitions

The [FDOCS-008](https://github.com/pchemguy/SQLiteInfoSchema/issues/205) task checkpoint `447fe515f6dfa777410c92471677bb2e03c2d860` is published and its closure is verified. Publish and close FDOCS-009, integrate preparation into `main`, close milestone 51 after verifying the merge, and activate the authorized feature phase.
