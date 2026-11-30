# Main documentation preparation

## Current scope and decisions

The maintainer requested development of the project with human document reviews. Preparation uses the SDD Manager default of one interactive pass. No future document has advance approval. The maintainer authorized routine repository operations and GitHub tracking throughout development. GitHub milestone [sdd-docs-main](https://github.com/pchemguy/SQLiteInfoSchema/milestone/1) covers preparation. Each implementation phase requires its own verified tracking before work begins.

| Source | Decision |
| --- | --- |
| Project request | Expose eleven read-only SQL shortcuts named `databases`, `tables`, `views`, `indexes`, `triggers`, `funcs`, `colls`, `mods`, `pragmas`, `comps`, and `stats`. The supplied reflection queries define their intended coverage, columns, and scan order. |
| Maintainer clarification | Build the extension into custom SQLite. Standalone loadable extension delivery is outside the project scope. |
| Maintainer clarification | Use the existing C entry points. All SQL object registration calls belong inside `infoschemaInit(sqlite3 *db)`. The built-in entry point `sqlite3InfoschemaInit` delegates to it. |
| Project instructions | New development utilities belong in `tools/` by default. Document their purpose, invocation, inputs, outputs, dependencies, and side effects. |

[DOCS_TASKS.md](DOCS_TASKS.md) owns the preparation task list. The maintainer accepted the project brief and has not selected an implementation task range.

## DOCS-001 initialization

- The verified base is `main` at `9262eb89d053f03e5b1cdeb52406236b7d76370f`. All four root files already existed. Their Git blobs match that base byte for byte. Nothing required copying at the repository root.
- The retained files are [AGENTS.md](../../AGENTS.md), [AI_DISCLOSURE.md](../../AI_DISCLOSURE.md), [SDD-MANAGER.md](../../SDD-MANAGER.md), and [SKILL_DISCOVERY_PROTOCOL.md](../../SKILL_DISCOVERY_PROTOCOL.md). This all-present result permits preparation to continue.
- Manual provenance was already established on `main` in `ca1e3d6`. The maintainer removed the working copy of the empty template in `3c6f7c2` and added the project record in `dc223ed`. The original template is still in the [bundled package](../../.agents/plugins/sdd-manager/assets/ai-logs/EXPLORE_DRIVE_TEMPLATE.md). The `design-docs/ai-logs` branch was established at the verified base, preserving that history. No new scaffold commit or merge was needed.
- Before establishing either preparation branch, GitHub readback verified milestone 1 and all nine linked issues, including exact titles, task markers, brief text, milestone membership, and open state. The preparation task list comes from the repository's SDD Manager 0.16.5 template. [HANDOFF.md](HANDOFF.md) records the starting branch and next checkpoint.

## Accepted project brief

[PROJECT.md](PROJECT.md) was accepted when the maintainer replied “Accept” to the first-pass DOCS-002 proposal on 30 November 2026. The accepted document is the exact Git blob `89aedf5bace992ea60e703eca451eac7cdaeb716` published in `edfb2727126b8f0e7b65ef77cf9909fa58398314`. It covers all eleven shortcuts, all sixteen measurements in `stats`, built-in delivery, and registration exclusively inside `infoschemaInit`.

The accepted scope uses the main schema for the four catalog listings and their counts, sorts `tables` by the catalog's `name` column, excludes the literal `sqlite_` prefix from tables, and splits compile options at the first `=`. Before review, checks on SQLite 3.53.1 exercised the reference queries with a main, temporary, and attached database, an implicit index, overloaded functions, and a connection-local collation. The corrected queries returned the expected rows and storage classes.

## Pending transitions

Initialization was published in `533a92ea7adf8a0e6290ad59e3d638b719f66342`, and GitHub readback confirmed that [DOCS-001](https://github.com/pchemguy/SQLiteInfoSchema/issues/1) closed as completed. After verified publication of this acceptance, close and read back [DOCS-002](https://github.com/pchemguy/SQLiteInfoSchema/issues/2). The next human checkpoint is the [DOCS-003 architecture proposal](https://github.com/pchemguy/SQLiteInfoSchema/issues/3).
