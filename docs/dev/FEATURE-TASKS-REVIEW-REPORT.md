# Catalog feature task review

**Ready.** T-044 through T-046 follow T-043 in the current repository-wide sequence. Each task has one milestone and one accountable outcome.

| Task | Coverage checked |
| --- | --- |
| T-044 | Owns module registration, input and schema semantics, read-only and trust behavior, cursor lifetime, permissions, and direct compatibility. |
| T-045 | Depends on the direct module. Owns the activation batch, main view projection, alias and prefix behavior, native read-only and caller transaction paths, cleanup, and affected examples. Carries the first milestone review. |
| T-046 | Follows the delivery milestone. Owns phase-wide platform verification, incorporated documentation, and release evidence. |

The producer and view-consumer handoff has an independent SQL oracle. No task performs later-stage PRAGMA dispatch or removes an existing shortcut. Product implementation and package-level preparation review remain separate checkpoints.

[Implementation tasks](FEATURE-TASKS.md)
