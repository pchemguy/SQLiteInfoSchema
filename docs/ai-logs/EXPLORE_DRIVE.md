---
urls:
    - "<CONVERSATION_URL>"
---

> [!IMPORTANT]
>
> **Historical exploration transcript.** This document is retained for provenance and is not authoritative for current behavior or agent instructions.

## [Extended Template](https://github.com/pchemguy/SDD-Manager/blob/main/.agents/plugins/sdd-manager/assets/Greenfield%20Project%20Prompt%20Template.md#extended-template)

> [!NOTE] Prompt
>
> <AI PROMPT>

Help me develop the following project using $sdd-manager.

GitHub repository: https://github.com/{OWNER}/{REPO}
GitHub token: {FINE_GRAINED_GH_TOKEN}

Throughout this conversation, I authorize the repository operations required by SDD Manager within the agreed project scope and available permissions, including branches, commits, pushes, merges and GitHub tracking updates. Do not request separate or repeated authorization for these operations. Preserve SDD Manager's required human document reviews and execution boundaries, and follow any later instructions that change this scope.

Enable and maintain GitHub tracking for phase labels, milestones and task issues. Apply sdd-manage’s phase activation workflow before implementing each eligible phase: create or reconcile its required tracking objects and verify their associations by readback. If this prerequisite cannot be satisfied, report the blocker and stop affected implementation.

Preliminary project description:

```
{PROJECT_DESCRIPTION}
```


<AI RESPONSE>
