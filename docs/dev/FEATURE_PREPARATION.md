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

The requested change specifies the prefix for every registered name. The proposed migration retires the unprefixed registrations in the same release. The brief review owns that compatibility decision. The future in-memory companion schema is a consumer of the renamed tables. Its automatic attachment and creation are a separate feature.

## Stage evidence

| Stage | Source and verification |
| --- | --- |
| FDOCS-001 | Compared all eleven `infoschemaDefs` entries with the native-query reference headings and confirmed their shared registration through `sqlite3_create_module`. A fresh connection on the custom SQLite 3.55.0 build exposed all eleven released names and zero proposed names in `pragma_module_list`. Verified the v0.5.0 tag target, campaign sequence, unoccupied preparation branch and existing [manual provenance setup](https://github.com/pchemguy/SQLiteInfoSchema/blob/c0633ee54be6dfe1e7525cbe272628e3d20b2fc2/AI_DISCLOSURE.md). Read back all nine campaign-qualified issues, their task markers and native milestone associations before creating the branch. [Pinned task template](https://github.com/pchemguy/SQLiteInfoSchema/blob/c0633ee54be6dfe1e7525cbe272628e3d20b2fc2/.agents/plugins/sdd-manager/assets/FEATURE_DOCS_TASKS_TEMPLATE.md) |
| FDOCS-002 | The [feature brief](FEATURE.md), Git blob `c4a706678266f440f0099e411f6ea5c142ea0e0a`, proposes the full rename map, retiring the former registrations and a v0.6.0 migration note. It covers registry visibility, client SQL, stored views and triggers, and companion-view sources. The proposal awaits the maintainer’s first approval. [Brief review #52](https://github.com/pchemguy/SQLiteInfoSchema/issues/52) |

FDOCS-001 was [published](https://github.com/pchemguy/SQLiteInfoSchema/commit/019c3c31c00c3f92457d0abe8a7d5ec241b9ff71) and [closed as completed](https://github.com/pchemguy/SQLiteInfoSchema/issues/51). FDOCS-003 becomes eligible after the brief is accepted and FDOCS-002 is published and closed.
