# Feature preparation record

## Identity and request

- Campaign `029_68a8f23` starts from `68a8f23fa88447d11a53b732eed3cf94dabc340b` on `main`.
- Preparation runs on `design-docs/029_68a8f23-live-hide-system` for integration into `main`. The intended implementation branch is `feature/029_68a8f23-live-hide-system` from the published preparation.
- The maintainer requested live system-object visibility through the third `isa()` argument and actual helper counts combined with SQL `UNION ALL`.
- The baseline owners are [architecture](ARCHITECTURE.md), [decomposition](DECOMPOSITION.md), [specification](SPEC.md), [delivery plan](PLAN.md), and [tasks](TASKS.md). The [feature documentation checklist](FEATURE_DOCS_TASKS.md) owns preparation checkoffs.

## Current control

- Interactive single-pass preparation covers live `hide_system` and companion catalog stats.
- Tracking is enabled under [repository guidance](../../AGENTS.md). Verified [milestone 51](https://github.com/pchemguy/SQLiteInfoSchema/milestone/51) and the nine qualified issues [#198–#206](https://github.com/pchemguy/SQLiteInfoSchema/milestone/51) against their task markers and milestone associations before repository writes.
- FDOCS-001 is published and its issue closure is verified. FDOCS-002 presents the [first feature brief](FEATURE.md) and pauses for approval.

## Decisions and applicability

- Request scope is connection-local visibility changes without detaching the companion, including `0` or omission to show system objects and `1` to hide them, and actual SQL counts from the helpers.
- The proposed brief preserves independent named provider behavior and the existing companion stats result contract. Examine provider composition and activation state in the design assessments after brief approval.

## Stage evidence

| Stage | Source and evidence |
| --- | --- |
| FDOCS-001 | Confirmed the published baseline and preparation ownership, and verified the tracking projection. Reused the initialized [manual provenance directory](../ai-logs/AGENTS.md) and its existing `design-docs/ai-logs` branch. The maintainer removed the copied transcript template in `3c6f7c2`. |
| FDOCS-002 | [First feature brief](FEATURE.md), blob `58486a7a66d61ee307545dea6ab7256446fd0650`, checked against the requested live toggle, default visibility, actual helper counts, and retained provider behavior. First approval pending. |

## Pending transitions

Context commit `828553891b4e7cdc54369b9dfd051d8a479ac7f7` is published and [FDOCS-001](https://github.com/pchemguy/SQLiteInfoSchema/issues/198) is closed as completed. [FDOCS-002](https://github.com/pchemguy/SQLiteInfoSchema/issues/199) remains open pending first brief approval. Dependent design starts after that checkpoint.
