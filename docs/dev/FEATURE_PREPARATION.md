# Inventory views preparation

| Item | Record |
| --- | --- |
| Campaign | `007_898313b` |
| Baseline and target | `main` at `898313b6178125465b1c3fbb361252db7fd2c458` (v0.8.2) |
| Preparation | `design-docs/007_898313b-inventory-views` |
| Implementation | `feature/007_898313b-inventory-views` from the published preparation merge |
| Archive | `docs/dev/features/007_898313b-inventory-views/` |
| Tracking | [Milestone 26](https://github.com/pchemguy/SQLiteInfoSchema/milestone/26) and nine verified FDOCS issue associations |
| Mode | Interactive, one pass. Pause for review of the feature brief. |

The maintainer requested six inventory views in the configured information schema, then directed that each backing virtual table keep its `is_` prefix and match its view's base name.

FDOCS-001 inspected the v0.8.2 implementation and activation contract, confirmed the scope and branch baseline, reused the project disclosure and provenance, and read back all nine preparation issues under milestone 26. The next stage is FDOCS-002.
