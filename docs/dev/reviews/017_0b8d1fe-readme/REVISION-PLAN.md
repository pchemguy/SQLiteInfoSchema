# README and release preparation

Revision `017_0b8d1fe` starts at [main, 0b8d1fe](https://github.com/pchemguy/SQLiteInfoSchema/commit/0b8d1fed339fe77dc50a3a542a96d87957a4e671) on `revision/017_0b8d1fe-readme` and returns to `main`. The maintainer accepted the full R01–R15 review, kept the existing section hierarchy, and requested publication of 0.6.0. The release supersedes the proposed temporary development label in R01.

## A-001 — Make the registry discoverable and verify the examples

- R01–R03, R05–R08 — Explain availability, distinguish registration from activation, compare builds, document dispatcher wiring and compatible sources, and specify what pytest verifies.
- R04, R09–R10 — Correct the missing parent rows in the sample SQL without adding usage instructions. Clarify the FTS5 requirement and rowid lookup case.
- R11–R15 — Link the registry from the opening, identify the license, explain the registry in the source guide and group compatibility guidance.

Compare headings and links, execute examples, verify the sample with foreign keys enabled, and test loadable and bundled builds. Record the outcome in REVISION-REPORT.md. No extension, test harness or SQL interface changes are planned.

After integration, prepare VERSION and RELEASE-NOTES.md on main, check the source and checksum against the release commit, then publish v0.6.0 and verify both downloads.
