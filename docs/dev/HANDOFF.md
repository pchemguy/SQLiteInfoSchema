# SQLite Info Schema handoff

Revision `018_42b39d0` makes `isa()` create-only. A valid call returns zero if the connection already has an InfoSchema companion. Aliases that are SQLite keywords are rejected, including `NULL`. To remove a companion, use SQLite's `DETACH DATABASE`.

- [Revision plan](reviews/018_42b39d0-isa-create-only/REVISION-PLAN.md)
- [Verification results](reviews/018_42b39d0-isa-create-only/REVISION-REPORT.md)
- [v0.14.0 release notes](../../RELEASE-NOTES.md)
