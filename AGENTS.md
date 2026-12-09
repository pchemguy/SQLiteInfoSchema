# Agent instructions

## Specification-driven development

This project uses the SDD Manager plugin for specification-driven development. If not already in the context, load `PLUGIN.md` from installed location or from `.agents/plugins/sdd-manager/PLUGIN.md` and the coordinator skill entry it references. If neither source is available, report the missing plugin before dependent workflow work.

**Follow the applicable SDD Manager workflows, including human checkpoints, Git publication and integration, and the tracking policy below.**

## Initialization

Execute the [skill and plugin discovery protocol](SKILL_DISCOVERY_PROTOCOL.md).

## Windows shell

On **Windows execution hosts only**, follow [WINDOWS_SHELL_POLICY.md](.agents/plugins/sdd-manager/assets/WINDOWS_SHELL_POLICY.md): CMD syntax, unavailable PowerShell/pwsh, temporary files for script text and shell operations, and the documented tool probe/recovery. This repository policy is independent of the plugin.

## Browser development

When developing or testing browser-based applications or browser extensions, follow [BROWSER_DEV_POLICY.md](.agents/plugins/sdd-manager/assets/BROWSER_DEV_POLICY.md). Prioritize Chromium and include Firefox by default; project documents may specify other choices. Use dedicated, isolated environments.

## Environment diagnostics

When Playwright is selected, follow [Playwright environment guidance](.agents/plugins/sdd-manager/assets/playwright.md) before dependent setup and execution, and when provisioning or browser runtime blocks required checks.

When a Vite-served module worker fails to start, especially from a linked Windows checkout or with an HTML entry response, follow [Vite worker-loading diagnostics](.agents/plugins/sdd-manager/assets/vite-worker-loading.md). Diagnose the loading stage before applying a workaround; this guidance does not apply to every SQLite or worker failure.

## Workflow continuity

For continuation, read `docs/dev/HANDOFF.md` and use `sdd-manage`'s continuity subworkflow to reconstruct later work from current development records and Git. The handoff describes a checkpoint, not necessarily the branch tip. At startup, inspect unfinished workflow branches against their recorded parents and request the continuation branch unless already selected. Preserve the recovered scope, approvals and stopping boundary.

## Human checkpoints

Present each necessary development-document proposal and its selected artifacts with concise substantive analysis and pause for acceptance before dependent work. Model/API-design artifacts share the decomposition checkpoint; contract artifacts share specification, without additional documentation tasks or approval rounds. Honor the user's requested implementation range and stop when it is complete.

The user may explicitly preapprove future checkpoints at any time. Retain the scope and conditions of that decision, including after interruption; do not repeat a covered approval request. Preapproval does not waive QC, resolve blockers or expand the authorized implementation range.

## Commits and publication

Keep each task's verified result, required evidence and completion checkbox in the same commit. Push every owned commit and verify remote containment before further work or another commit, unless the user explicitly directs local-only or deferred publication.

Use SDD Manager's integration procedure at the authorized complete boundary.

## GitHub tracking

Enable and maintain GitHub tracking for documentation preparation and implementation **by default**. The user may disable tracking, select local-only work or choose another supported backend. Preserve an established choice through interruptions and access failures; copying this template does not reset it.

Follow `sdd-manage`'s preparation and phase-activation workflows for required tracking readiness and lifecycle updates. Reconcile uncertain effects before retrying and report unmet prerequisites before dependent work.

## Versioning and releases

After each verified implementation phase is integrated, publish a GitHub release from the corresponding source on the default branch. Keep the semantic version in `VERSION`, tag it as `vMAJOR.MINOR.PATCH`, and record the user-facing changes in `RELEASE-NOTES.md`. Each release distributes the tracked `src/infoschema.c` as `infoschema.c` alongside `infoschema.c.sha256`. The tag's source archives contain the complete build and test tree.

## Project guidance

Maintain project-specific navigation and validated setup/check commands here as they become established. Do not invent commands, paths, requirements or completion claims.

## C source formatting

Use one blank line between logical blocks inside a function. Use exactly two blank lines between function definitions. Keep a function's leading comment with its definition.

Write each explicitly initialized struct field on its own line. Align the equals signs of designated initializers within each struct initializer.

Place all file-scope `typedef` declarations in `src/infoschema.c` inside its embedded header section.

## Desktop client verification

For changes to connection initialization, automatic activation, or attachment, run both DB Browser for SQLite and SQLiteStudio (Letos) against the candidate SQLite core with automatic activation enabled. Record the client versions, platform, and results.

- In DB Browser, choose **File > New In-Memory Database**. In the table dialog, create `q` with `Field1 INTEGER`. The previous regression left the schema selector empty, generated `CREATE TABLE ""."q"`, and reported “No database file opened”.
- In SQLiteStudio, open a fresh writable database file and create the same table. In both clients, insert 42 and run the query below. Expect one row, `(42, 'q')`. In SQLiteStudio, commit, close the file, and reopen it to confirm the row persists.

```sql
INSERT INTO main.q VALUES (42);
SELECT q.Field1, s.name
FROM main.q AS q JOIN information_schema.main_schema AS s ON s.name = 'q'
WHERE s.type = 'table';
```

- In DB Browser’s **Execute SQL** tab, detach the default schema and run `SELECT isa();` as a separate statement. Fetch its NULL result, confirm all views listed in the [view reference](docs/dev/PROJECT.md) exist, and verify that reverting an outstanding edit to `main` preserves the views. Check the attached name with `PRAGMA database_list;`, then switch to **Database Structure**, press **F5**, and confirm the schema and its views appear in the tree. Run this with the bundled core. DB Browser wraps writable editor queries in a savepoint and may fetch the result again with `LIMIT 50 OFFSET 0`. See the [V1 savepoint fix](https://github.com/pchemguy/SQLiteInfoSchemaV1/commit/0c4025f3d524aa3ca0275d1747cf5d1ca737e8f3).

DB Browser checks the database on a temporary connection before opening the editor. Automatic activation must succeed on that first connection for the Create Table dialog to work. See the [original V1 attachment fix](https://github.com/pchemguy/SQLiteInfoSchemaV1/commit/c7fe8a9a1911ddf5540b549d8f00a1bf2490c8f2).
