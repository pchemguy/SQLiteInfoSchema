# README composition and reference

Revision 007 starts from main at adb8131 and returns to main. It implements the reviewed README outline for SQL users, build integrators and maintainers.

- [x] A-001 — Rewrite the README with an executable quick start, a two-part reference covering all inventories and stats metrics, the activation lifecycle, both DB Browser regressions and remedies, architecture, build and test paths, and an extension guide for the single C source. Link the canonical SQL and test schema where readers use them. Identify SQLiteExtensionTemplate as the baseline and link the main harness and its MSVC and GCC guides. Check examples, names, column layouts and links against the repository and both SQLite build modes.

## Amendment after the initial merge

The original revision merged into main at c745318. The maintainer requested a follow-up to the DB Browser notes from that checkpoint.

- [x] A-002 — Document the 3.13.1 GUI detach crash, the SQL workaround, and the maintainer's successful check on nightly 3.13.99. Check the V1 records and verify the SQL sequence against the current extension before returning to main.

- [x] A-003 — Refine the GUI detach note after merge 2adb04a using the supplied Linux observations, the stock SQLite control, and the verified upstream source change.
