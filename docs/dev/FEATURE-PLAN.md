# Phase 5 — Reflection in stored views and triggers

Phase 5 follows the released [phase 4](PLAN.md) and v0.4.1. It delivers the stored-schema behavior as one backwards-compatible feature release, v0.5.0. The campaign branch starts at the verified preparation merge into `main`.

| Milestone | Outcome and exit |
| --- | --- |
| 5.1 — Stored-schema access | Configure the shared constructor. Exercise failure cleanup and successful recovery. Cover all eleven shortcuts in persistent views, executed persistent triggers, and companion views in an explicitly attached in-memory database. Check both trust settings, connection-local metadata, main catalog scope, authorization and read-only compatibility. Publish the milestone review with the final delivery task. |
| 5.2 — Phase review | Review the complete diff, custom SQLite test evidence, public documentation and incorporated project contracts. Reconcile all task evidence and the feature documents. Integrate the verified result and publish v0.5.0 with the reviewed source and checksum. |

Earlier phases supplied the [reference queries](spec/shortcuts.md), the custom-build pytest fixture, and native constructor/cursor probes. The feature adds focused coverage at those existing boundaries. The [specification](FEATURE-SPEC.md) defines the assertions. The future automatic in-memory attachment and companion-view definitions belong to a later campaign.
