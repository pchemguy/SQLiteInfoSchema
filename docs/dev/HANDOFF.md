# SQLite Info Schema handoff

Campaign `022_15a9d26` opens the retirement of the built-in `is__*` reflection shortcuts. The starting release is v0.17.0, which moved the companion stats view to its schema-aware helper. [Previous campaign](features/021_29df7be-stats-backing/README.md)

## Feature preparation

- The preparation branch is `design-docs/022_15a9d26-retire-is-shortcuts`, created from `main` at `15a9d26527bd8e1d54c4cc9704e1eba4d0990105`. The preparation merge target and intended implementation parent are `main`.
- The [preparation record](FEATURE_PREPARATION.md) owns scope, decisions, current stage and review evidence. The [documentation tasks](FEATURE_DOCS_TASKS.md) own completion status. GitHub tracks them in [milestone 47](https://github.com/pchemguy/SQLiteInfoSchema/milestone/47).
- The requested boundary is the new feature brief for human review. Recover subsequent decisions from the preparation record and the [brief review task](https://github.com/pchemguy/SQLiteInfoSchema/issues/179).
