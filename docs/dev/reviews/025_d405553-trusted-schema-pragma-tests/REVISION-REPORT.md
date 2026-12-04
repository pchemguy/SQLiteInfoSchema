# Native PRAGMA trust test revision result

Campaign 025 starts at `d405553ca677effc9f1a40939093f8eea8bb1cef`. The working branch is `revision/025_d405553-trusted-schema-pragma-tests` and the integration target is `main`.

- **A-001 and R-001.** [The dedicated module](../../../../infoschema/tests/test_trusted_schema_pragmas.py) uses a blank in-memory main database and explicitly attaches `"information-schema"`. It verifies both trust settings for native and table-valued PRAGMA calls. For all 16 names and both creation settings, creation succeeds, untrusted reads fail with the expected virtual-table error, and trusted reads succeed. Existing extension-specific tests remain in the suite.
- **A-002.** The [README](../../../../README.md#companion-views-and-helpers) explains why successful creation does not establish that a view over a native table-valued PRAGMA is readable with trusted schema disabled. It links the test and explains the role of the extension's innocuous backing instances.

Verified with the project GCC harness and custom SQLite 3.55.0, source ID `2026-12-03 21:45:30 11052f14bb7032e359c1d874322142a8e8214d0d0bc01fe00e2f9099ecc67beb`. The focused module passed all 32 cases. The full suite passed all 194 cases from the repository root and `infoschema/` with default activation and with `SQLITE_OMIT_INFOSCHEMA_AUTOACTIVATE`. Native Windows verification was outside this run.
