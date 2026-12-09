# Delivery plan

Phase 2 delivers the remaining inventories together so every inter-view reference has a provider. Milestone 2.1 implements the eleven descriptors and connection-local template resolution, and compares the views and helpers with the canonical SELECTs. Milestone 2.2 verifies both builds and desktop activation, integrates the public and development documentation and prepares the source release. The existing published source, compiler headers, FTS5 fixture, pytest suite and SQLite GUI clients are the verification inputs.

Reuse src/infoschema.c, including its embedded header, infoschema/tests/ and its schema.sql fixture, README.md, docs/dev/ and the existing release artifacts. Product code requires no additional translation unit, data file or external dependency.
