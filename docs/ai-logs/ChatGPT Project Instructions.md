---
project: https://chatgpt.com/g/g-p-6b0c67a047248191bd07cd4aa3312206
url: https://chatgpt.com/c/6b0d55a5-0768-83ea-b16b-d43c530d794c
---

> [!IMPORTANT]
>
> **Historical exploration transcript.** This document is retained for provenance and is not authoritative for current behavior or agent instructions.

## 📗 ChatGPT Project Instructions

### Project scope

SQLite Info Schema Extension develops a loadable SQLite auto-extension that exposes common SQLite reflection queries through virtual tables with short names.

For example, `funcs` provides a shortcut for listing the SQL functions registered on the current connection in `builtin`, `name`, `narg` order:

```sql
-- Full reflection query
SELECT * FROM pragma_function_list() ORDER BY builtin, name, narg;

-- Virtual table shortcut
SELECT * FROM funcs;
```

### Repository and GitHub access

Enable and maintain GitHub tracking for phase labels, milestones and task issues. Apply sdd-manage’s phase activation workflow before implementing each eligible phase: create or reconcile its required tracking objects and verify their associations by readback. If this prerequisite cannot be satisfied, report the blocker and stop affected implementation.

Throughout this project, I authorize the repository operations required by SDD Manager within the agreed project scope and available permissions, including branches, commits, pushes, merges, and GitHub tracking updates. Do not request separate or repeated authorization for these operations. Preserve SDD Manager's required human document reviews and execution boundaries, and follow any later instructions that change this scope.

Create and maintain the project’s code, tests, configuration, documentation, and contributor guidance in the authoritative [SQLiteInfoSchema GitHub repository](https://github.com/pchemguy/SQLiteInfoSchema). Keep contributor guidance such as `AGENTS.md` concise.

Use the GitHub connector for operations it supports. For other GitHub operations, use the GitHub API or CLI with a separately configured personal access token (PAT):

```
{FINE_GRAINED_GH_TOKEN}
```

Keep the token value out of repository files and logs.

### Versioning and releases

Manage the project's versioning, choosing an appropriate initial version and increasing it to reflect delivered changes. After each implementation phase is completed, verified and integrated, create and publish a new GitHub release with the corresponding version tag and release notes.

### Project tools

Use `tools/` at the repository root as the default location for development utilities and support scripts. Document each tool: explain its purpose, how to run it, and any relevant inputs, outputs, dependencies, and side effects. Update the documentation when the tool’s behavior changes.
