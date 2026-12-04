# SQLite Info Schema handoff

Campaign 025 is open on `revision/025_d405553-trusted-schema-pragma-tests` from `d405553ca677effc9f1a40939093f8eea8bb1cef` with `main` as its integration target.

The isolated probe found that SQLite accepts the view definitions under both trust settings and rejects their use when trusted schema is disabled. The dedicated test module and user-facing documentation are pending a decision on the expected outcome.

- [Review report](reviews/025_d405553-trusted-schema-pragma-tests/REVIEW-REPORT.md)
- [Revision plan](reviews/025_d405553-trusted-schema-pragma-tests/REVISION-PLAN.md)
