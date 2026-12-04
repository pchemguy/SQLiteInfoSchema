# Feature preparation record

## Identity and request

- Campaign `029_68a8f23` starts from `68a8f23fa88447d11a53b732eed3cf94dabc340b` on `main`.
- Preparation runs on `design-docs/029_68a8f23-live-hide-system` for integration into `main`. The intended implementation branch is `feature/029_68a8f23-live-hide-system` from the published preparation.
- The maintainer requested live system-object visibility through the third `isa()` argument and actual helper counts combined with SQL `UNION ALL`.
- The maintainer clarified that public `stats` always uses `main`, withdrawing the earlier request for live target selection. Direct helpers retain their existing schema arguments.
- The baseline owners are [architecture](ARCHITECTURE.md), [decomposition](DECOMPOSITION.md), [specification](SPEC.md), [delivery plan](PLAN.md), and [tasks](TASKS.md). The [feature documentation checklist](FEATURE_DOCS_TASKS.md) owns preparation checkoffs.

## Current control

- Interactive single-pass preparation covers live `hide_system` and helper-backed stats counts.
- Tracking is enabled under [repository guidance](../../AGENTS.md). Verified [milestone 51](https://github.com/pchemguy/SQLiteInfoSchema/milestone/51) and the nine qualified issues [#198–#206](https://github.com/pchemguy/SQLiteInfoSchema/milestone/51) against their task markers and milestone associations before repository writes.
- FDOCS-001 through FDOCS-003 are published and their issue closures are verified. The maintainer accepted the [component design](FEATURE_DECOMPOSITION.md) with the clarification that every schema-aware public companion view uses `main`.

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

## Pending transitions

The [FDOCS-003](https://github.com/pchemguy/SQLiteInfoSchema/issues/200) assessment checkpoint `89306f0986695e2a6263c9810209e7d97d3bb56b` is published and its closure is verified. Publish the FDOCS-004 approval and close [its design issue](https://github.com/pchemguy/SQLiteInfoSchema/issues/201) before FDOCS-005 specification work.
