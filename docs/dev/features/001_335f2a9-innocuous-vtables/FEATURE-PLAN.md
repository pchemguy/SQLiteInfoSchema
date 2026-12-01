# Phase 5 — Stored-schema reflection

Phase 5 follows the released [phase 4](../../PLAN.md) and v0.4.1. It delivers the stored-schema behavior as one backwards-compatible feature release, v0.5.0. The campaign branch starts at the verified preparation merge into `main`.

| Milestone | Outcome and exit |
| --- | --- |
| 5.1 — Stored-schema access | Configure the shared constructor. Exercise failure cleanup and successful recovery. Cover all eleven shortcuts in persistent views, executed persistent triggers, and companion views in an explicitly attached in-memory database. Check both trust settings, connection-local metadata, main catalog scope, authorization and read-only compatibility. Publish the milestone review with the final delivery task. |
| 5.2 — Phase review | Review the complete diff, custom SQLite test evidence, public documentation and incorporated project contracts. Reconcile all task evidence and the feature documents. Integrate the verified result and publish v0.5.0 with the reviewed source and checksum. |

Earlier phases supplied the [reference queries](../../spec/shortcuts.md), the custom-build pytest fixture, and native constructor/cursor probes. The feature adds focused coverage at those existing boundaries. The [specification](FEATURE-SPEC.md) defines the assertions. The future automatic in-memory attachment and companion-view definitions belong to a later campaign.

## Repository layout

| Owner | Change |
| --- | --- |
| [Extension source](../../../../src/infoschema.c) | Configure the shared constructor. Keep the SQL projections in their existing definitions. |
| [Native fault probe](../../../../infoschema/tests/native/faults.c) | Observe configuration calls and simulate the returned error. |
| [Pytest suite](../../../../infoschema/tests) | Stored-schema cases use the existing custom-runtime and SQL-reference fixtures. |
| [README](../../../../README.md), [main specification](../../SPEC.md) and [reference queries](../../spec/shortcuts.md) | Explain view use and the boundary of the module declaration. |
| `docs/dev/features/001_335f2a9-innocuous-vtables/` | Milestone, phase and final reports and the archived preparation package. |
| `VERSION` and `RELEASE-NOTES.md` | Minor release with stable `infoschema.c` and `infoschema.c.sha256` asset names. |
