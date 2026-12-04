# Feature preparation record

## Identity and request

- Campaign `029_68a8f23` starts from `68a8f23fa88447d11a53b732eed3cf94dabc340b` on `main`.
- Preparation runs on `design-docs/029_68a8f23-live-hide-system` for integration into `main`. The intended implementation branch is `feature/029_68a8f23-live-hide-system` from the published preparation.
- The maintainer requested live system-object visibility through the third `isa()` argument and actual helper counts combined with SQL `UNION ALL`.
- The maintainer added public `stats` target selection to the scope after confirming that the view stays on `main` today while a direct `"~stats"('aux')` call reports `aux`.
- The baseline owners are [architecture](ARCHITECTURE.md), [decomposition](DECOMPOSITION.md), [specification](SPEC.md), [delivery plan](PLAN.md), and [tasks](TASKS.md). The [feature documentation checklist](FEATURE_DOCS_TASKS.md) owns preparation checkoffs.

## Current control

- Interactive single-pass preparation covers live `hide_system`, helper-backed stats counts, and target schema selection for the public `stats` view.
- Tracking is enabled under [repository guidance](../../AGENTS.md). Verified [milestone 51](https://github.com/pchemguy/SQLiteInfoSchema/milestone/51) and the nine qualified issues [#198–#206](https://github.com/pchemguy/SQLiteInfoSchema/milestone/51) against their task markers and milestone associations before repository writes.
- FDOCS-001 is published and its issue closure is verified. The maintainer approved the [revised feature brief](FEATURE.md) after it was published at `2065b3baa48a12bb9e8d46860de4e131ad44c437`. Next assess reuse of the main architecture at FDOCS-003.

## Decisions and applicability

- Request scope is connection-local visibility changes without detaching the companion, including `0` or omission to show system objects and `1` to hide them, and actual SQL counts from the helpers.
- The proposed brief preserves independent named provider behavior and the existing companion stats result contract. Examine provider composition and activation state in the design assessments after brief approval.
- The revised brief proposes an explicit connection-local SQL selection for public `stats`, with `main` as the initial target. Design and specification own the selection API and error behavior. Verify that changing the target on an active companion switches both header measurements and helper counts, and that explicit helper calls continue to use their argument.

## Stage evidence

| Stage | Source and evidence |
| --- | --- |
| FDOCS-001 | Confirmed the published baseline and preparation ownership, and verified the tracking projection. Reused the initialized [manual provenance directory](../ai-logs/AGENTS.md) and its existing `design-docs/ai-logs` branch. The maintainer removed the copied transcript template in `3c6f7c2`. |
| FDOCS-002 | [Revised feature brief](FEATURE.md), blob `7e6aa3ee339850387ca678f81ab44ac2ae949a12`, checked against the live toggle, actual helper counts, and public stats schema selection. The maintainer accepted this revision with “ok” in response to its publication. It supersedes the original unapproved proposal at `3be1b5dbd0b4db9a5f04dffc0b76c49498b43df1`. |

## Pending transitions

Context commit `828553891b4e7cdc54369b9dfd051d8a479ac7f7` is published and [FDOCS-001](https://github.com/pchemguy/SQLiteInfoSchema/issues/198) is closed as completed. Publish the approval checkpoint, then close and verify [FDOCS-002](https://github.com/pchemguy/SQLiteInfoSchema/issues/199) before dependent design.
