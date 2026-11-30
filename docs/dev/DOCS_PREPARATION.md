# Main documentation preparation

## Current scope and decisions

The maintainer requested development of the project with human document reviews. Preparation uses the SDD Manager default of one interactive pass. No future document has advance approval. The maintainer authorized routine repository operations and GitHub tracking throughout development. GitHub milestone [sdd-docs-main](https://github.com/pchemguy/SQLiteInfoSchema/milestone/1) covers preparation. Each implementation phase requires its own verified tracking before work begins.

| Source | Decision |
| --- | --- |
| Project request | Expose eleven read-only SQL shortcuts named `databases`, `tables`, `views`, `indexes`, `triggers`, `funcs`, `colls`, `mods`, `pragmas`, `comps`, and `stats`. The supplied reflection queries define their intended coverage, columns, and scan order. |
| Maintainer clarification | Build the extension into custom SQLite. Standalone loadable extension delivery is outside the project scope. |
| Maintainer clarification | Use the existing C entry points. All SQL object registration calls belong inside `infoschemaInit(sqlite3 *db)`. The built-in entry point `sqlite3InfoschemaInit` delegates to it. |
| Project instructions | New development utilities belong in `tools/` by default. Document their purpose, invocation, inputs, outputs, dependencies, and side effects. |

[DOCS_TASKS.md](DOCS_TASKS.md) owns the preparation task list. The maintainer has accepted the brief, architecture, component decomposition, and specification with its reference SQL. Implementation range selection is pending.

## DOCS-001 initialization

- The verified base is `main` at `9262eb89d053f03e5b1cdeb52406236b7d76370f`. All four root files already existed. Their Git blobs match that base byte for byte. Nothing required copying at the repository root.
- The retained files are [AGENTS.md](../../AGENTS.md), [AI_DISCLOSURE.md](../../AI_DISCLOSURE.md), [SDD-MANAGER.md](../../SDD-MANAGER.md), and [SKILL_DISCOVERY_PROTOCOL.md](../../SKILL_DISCOVERY_PROTOCOL.md). This all-present result permits preparation to continue.
- Manual provenance was already established on `main` in `ca1e3d6`. The maintainer removed the working copy of the empty template in `3c6f7c2` and added the project record in `dc223ed`. The original template is still in the [bundled package](../../.agents/plugins/sdd-manager/assets/ai-logs/EXPLORE_DRIVE_TEMPLATE.md). The `design-docs/ai-logs` branch was established at the verified base, preserving that history. No new scaffold commit or merge was needed.
- Before establishing either preparation branch, GitHub readback verified milestone 1 and all nine linked issues, including exact titles, task markers, brief text, milestone membership, and open state. The preparation task list comes from the repository's SDD Manager 0.16.5 template. [HANDOFF.md](HANDOFF.md) records the starting branch and next checkpoint.

## Accepted project brief

[PROJECT.md](PROJECT.md) was accepted when the maintainer replied “Accept” to the first-pass DOCS-002 proposal on 30 November 2026. The accepted document is the exact Git blob `89aedf5bace992ea60e703eca451eac7cdaeb716` published in `edfb2727126b8f0e7b65ef77cf9909fa58398314`. It covers all eleven shortcuts, all sixteen measurements in `stats`, built-in delivery, and registration exclusively inside `infoschemaInit`.

The accepted scope uses the main schema for the four catalog listings and their counts, sorts `tables` by the catalog's `name` column, excludes the literal `sqlite_` prefix from tables, and splits compile options at the first `=`. Before review, checks on SQLite 3.53.1 exercised the reference queries with a main, temporary, and attached database, an implicit index, overloaded functions, and a connection-local collation. The corrected queries returned the expected rows and storage classes.

## Accepted architecture

[ARCHITECTURE.md](ARCHITECTURE.md) was accepted when the maintainer replied “ok” to the DOCS-003 review request on 30 November 2026. The approved first-pass document is Git blob `f0818ec04d8fbff4893ce9026d2aafc0736891b6` at proposal commit `97e71db7a0aea8917160eef7b92d70198a5a42bc`. The design registers one shared eponymous-only module under eleven names. Each name supplies a fixed definition, and each cursor runs its own statement on the caller's connection. SQLite handles outer filtering and sorting. Catalog listings and counts share their selection predicates.

The repository's Tcl generator recognized the existing entry point in a disposable copy of `src/infoschema.c` and emitted a call guarded by `SQLITE_ENABLE_INFOSCHEMA`. The staged source and generated dispatcher passed a C syntax check with the SQLite 3.53.1 header. Preprocessing with `SQLITE_CORE` produced identical C before and after staging. Separate SQLite 3.53.1 connections confirmed the connection scope of function registrations and attachments. Native queries also checked main-schema selection, `NULL` autoindex SQL, and ordinary table-name precedence over an eponymous module. These checks exercise the existing build inputs and SQLite behavior. End-to-end verification of the eleven shortcuts belongs to implementation.

## Accepted component decomposition

The maintainer replied “ok” to the DOCS-004 review request on 30 November 2026, accepting [DECOMPOSITION.md](DECOMPOSITION.md) and its inline model and API design. The accepted first-pass Git blob is `a0da40f4680076072e50f60d338c6a6c75c24d26` at proposal commit `bef84a6f13a31475f3696438368f699e9cca1da6`. It specifies the dispatcher's C interface, registration inside `infoschemaInit`, the immutable shortcut definition, the connected table, and the cursor. Each scan owns a fresh prepared statement and exposes one-based row IDs. The definitions preserve the native PRAGMA column declarations.

On SQLite 3.53.1, inspection confirmed untyped visible columns for the five PRAGMA shortcuts and TEXT declarations for the four schema projections. A native one-argument function matched `narg = 1` and did not match `narg = '1'`. Separate statements on one connection advanced independently, and closing one preserved the other's position. The native queries also preserved NULL autoindex SQL and integer/text result types. The SQLite callback declarations and column-value interface were checked against the proposed design. Extension behavior will be exercised during implementation.

## Accepted specification and reference SQL

The maintainer replied “OK” to the DOCS-005 review request on 30 November 2026, accepting [SPEC.md](SPEC.md), blob `0a3f617c68818c3c446afdf9a2a36b6bacbc7654`, and its [shortcut reference queries](spec/shortcuts.md), blob `83e857e632a82f9fcf12b15591ec9df563cbeb95`, as published in `7df2cfe81460d8f2c38ab7454ca2ba3b96da670f`. The root owns the SQL, lifecycle, and error guarantees and end-to-end acceptance. The linked reference owns the eleven query projections and the sixteen ordered statistics. [DECOMPOSITION.md](DECOMPOSITION.md) owns the accepted model and API design.

The [SPEC conformance review](SPEC-REVIEW-REPORT.md), blob `86ed7a1e6363b7497982fb720344f677dbab2333`, records a Ready technical result. Two findings were corrected and rechecked. All eleven native reference queries passed in three connection scenarios on SQLite 3.53.1. The decomposition acceptance is recorded in `4beb14bef204b6251e55d7adc4031a6b98325356`. GitHub readback confirmed [DOCS-004](https://github.com/pchemguy/SQLiteInfoSchema/issues/4) closed as completed.

## Pending transitions

Publish and verify this acceptance, then close [DOCS-005](https://github.com/pchemguy/SQLiteInfoSchema/issues/5) as completed and verify the issue state. The next human review covers the delivery strategy under [DOCS-006](https://github.com/pchemguy/SQLiteInfoSchema/issues/6). Physical layout follows acceptance of that strategy.
