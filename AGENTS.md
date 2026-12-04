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

## Project guidance

Maintain project-specific navigation and validated setup/check commands here as they become established. Do not invent commands, paths, requirements or completion claims.

The [project brief](docs/dev/PROJECT.md) defines the SQL reflection interface. Use the [architecture](docs/dev/ARCHITECTURE.md) and [component decomposition](docs/dev/DECOMPOSITION.md) for integration and C interfaces, the [specification](docs/dev/SPEC.md) for SQL behavior, and the [delivery plan](docs/dev/PLAN.md) and [repository layout](docs/dev/layout.md) for phases and file ownership. [Preparation tasks](docs/dev/DOCS_TASKS.md) and the [decision record](docs/dev/DOCS_PREPARATION.md) track document reviews.

All SQL object registrations belong in `infoschemaInit` in [src/infoschema.c](src/infoschema.c). The [MSVC build driver](sqlite_msbuild.bat) discovers project hooks at the root. Run `pytest` from the repository root or from `infoschema/` to collect the same suite. Put new development utilities in `tool/` and document them there.

The [implementation task list](docs/dev/TASKS.md) covers each phase. When Linux pytest needs custom SQLite, use the [GCC and Conda setup](https://github.com/pchemguy/SQLite-ICU-MinGW/tree/master/Current/GCC). Enable the current checkout's Info Schema source through a local hook in a disposable GCC harness. Reuse a matching prefix or run its `sqlite_build_conda.sh` wrapper there. Use the selected output root's `conda/bin/python` to run pytest from this repository, and verify both the loaded library and `SELECT isa(); SELECT * FROM information_schema.functions;` on a fresh connection. See the [local build and pytest recipe](tool/README.md#run-pytest-with-the-custom-library) for both GCC presets and the Windows DLL check.

## Versioning and releases

After each verified implementation phase is integrated, publish a GitHub release from the corresponding source on the default branch. Keep the semantic version in `VERSION`, tag it as `vMAJOR.MINOR.PATCH`, and record the user-facing changes in `RELEASE-NOTES.md`. For the initial four phases, advance the minor version as each phase adds SQL shortcuts. Each release distributes the tracked `src/infoschema.c` as `infoschema.c` alongside `infoschema.c.sha256`. The tag's source archives contain the complete build and test tree.
