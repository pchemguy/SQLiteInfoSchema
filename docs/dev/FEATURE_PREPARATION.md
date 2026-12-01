# Preparation for the `is_` virtual-table rename

## Campaign and request

| Item | Record |
| --- | --- |
| Campaign | `002_c0633ee` |
| Released starting point | [v0.5.0](https://github.com/pchemguy/SQLiteInfoSchema/releases/tag/v0.5.0), `main` at [`c0633ee54be6dfe1e7525cbe272628e3d20b2fc2`](https://github.com/pchemguy/SQLiteInfoSchema/commit/c0633ee54be6dfe1e7525cbe272628e3d20b2fc2) |
| Preparation branch and integration target | `design-docs/002_c0633ee-is-vtable-prefix` into `main` |
| Intended implementation branch | `feature/002_c0633ee-is-vtable-prefix`, from `main` after preparation integration |
| Reserved archive location | `docs/dev/features/002_c0633ee-is-vtable-prefix/` |
| Preparation tracking | [Milestone 17](https://github.com/pchemguy/SQLiteInfoSchema/milestone/17), issues [#51](https://github.com/pchemguy/SQLiteInfoSchema/issues/51) through [#59](https://github.com/pchemguy/SQLiteInfoSchema/issues/59) |
| Stage ownership | [Feature documentation tasks](FEATURE_DOCS_TASKS.md) |

The maintainer requested a feature campaign to prefix the SQL names of all defined virtual tables with `is_` and selected autodoc. The released [registration source](https://github.com/pchemguy/SQLiteInfoSchema/blob/c0633ee54be6dfe1e7525cbe272628e3d20b2fc2/src/infoschema.c), [project brief](PROJECT.md), [SQL reference](spec/shortcuts.md) and [specification](SPEC.md) define the starting surface.

## Pass and decisions

This single pass covers the name change and its SQL consumers. The maintainer reviews the feature brief first. Acceptance covers the remaining design, specification, delivery plan, layout and implementation task documents in this pass. Technical reviews still apply. The pass ends after FDOCS-008, before the final package review.

The maintainer approved retiring all unprefixed registrations in v0.6.0 when accepting the feature brief. The future in-memory companion schema is a consumer of the renamed tables. Its automatic attachment and creation are a separate feature.

## Stage evidence

| Stage | Source and verification |
| --- | --- |
| FDOCS-001 | Compared all eleven `infoschemaDefs` entries with the native-query reference headings and confirmed their shared registration through `sqlite3_create_module`. A fresh connection on the custom SQLite 3.55.0 build exposed all eleven released names and zero proposed names in `pragma_module_list`. Verified the v0.5.0 tag target, campaign sequence, unoccupied preparation branch and existing [manual provenance setup](https://github.com/pchemguy/SQLiteInfoSchema/blob/c0633ee54be6dfe1e7525cbe272628e3d20b2fc2/AI_DISCLOSURE.md). Read back all nine campaign-qualified issues, their task markers and native milestone associations before creating the branch. [Pinned task template](https://github.com/pchemguy/SQLiteInfoSchema/blob/c0633ee54be6dfe1e7525cbe272628e3d20b2fc2/.agents/plugins/sdd-manager/assets/FEATURE_DOCS_TASKS_TEMPLATE.md) |
| FDOCS-002 | The maintainer accepted the [published feature brief](https://github.com/pchemguy/SQLiteInfoSchema/blob/8e48307a1e79c77f5169514819f565dd2e2bd164/docs/dev/FEATURE.md), blob `c4a706678266f440f0099e411f6ea5c142ea0e0a`, in response to the question naming retirement of the old names. Approval covers all eleven mappings, the breaking v0.6.0 migration and the document pass through FDOCS-008. The final package review has its own checkpoint. [Brief review #52](https://github.com/pchemguy/SQLiteInfoSchema/issues/52) |
| FDOCS-003 | The published [architecture](ARCHITECTURE.md) (blob `63167c14441541a36a275738fc503606090a377f`) already assigns each SQL name to an immutable definition. Traced the [registration loop and shared constructor](../../src/infoschema.c) (blob `d0dcb080104a6f32c02aa8870b04eafa7cfb02cb`) from the dispatcher through `sqlite3_create_module(db, def->zName, …)` to declaration and `SQLITE_VTAB_INNOCUOUS`. Reusing that path covers all mappings with one registration per definition and keeps the caller’s connection responsible for SQL resolution. An architectural overlay adds no new design. The pass approval accepts this reuse. |
| FDOCS-004 | The [component decomposition](DECOMPOSITION.md) (blob `536790238bb217d71d7fca044e51c85d49060afc`) assigns the SQL identifier, declaration and backing SELECT to separate fields of `InfoschemaDef`. Compared the eleven `zName` values with every [SQL reference heading](spec/shortcuts.md) and every entry of the accepted map. Traced the headings into [the pytest comparator](../../infoschema/tests/contracts.py) and [shell and stored-SQL cases](../../infoschema/tests/test_surface.py). Public identifiers and caller SQL are the affected interfaces. Native PRAGMA identifiers, statistics keys, the private `probe_funcs` test module and existing cursor ownership have separate meanings. The pass adopts the existing components and model with the accepted public name map. |
| FDOCS-005 | The [feature specification](FEATURE-SPEC.md), blob `087b2fc0bbf0dadc25d99f9e52e777c7a677db8e`, defines exact new registrations, clean-handle legacy failure, caller-owned name resolution, native SQL parity and application-managed upgrades for stored views and triggers. The [specification review](FEATURE-SPEC-REVIEW-REPORT.md) records the source comparison and a SQLite 3.55.0 baseline experiment with missing and resolved stored references at both trust settings. Ready for planning under the accepted pass. |
| FDOCS-006 | The [delivery plan](FEATURE-PLAN.md), strategy blob `14c9852aa30d0c7f184dc916307d8d3a222514b8`, assigns the breaking change to Phase 6 with one delivery milestone and a dedicated phase review. The [strategy review](FEATURE-PLAN-REVIEW-REPORT.md) traced all five specification acceptance groups through milestone exits, the phase activation prerequisite and publication from integrated `main`. The single delivery milestone keeps all eleven names and consumers in the same release. Strategy accepted under the document pass. |
| FDOCS-007 | The [plan and file allocation](FEATURE-PLAN.md), blob `f7fb02230019aba8b0d467d8d51e74a479038fdb`, identify the producing `zName` fields, heading-based SQL oracle, fixtures, application SQL, live guidance and output owners. Reused the [main layout](layout.md) at `57b223a121cf20c86d08c932ba834fb29875844b`. The [combined review](FEATURE-PLAN-REVIEW-REPORT.md#revision-1--review-of-the-repository-layout) checked source-to-test paths, the archive boundary and relative links. Strategy and layout are accepted for task derivation under the document pass. |
