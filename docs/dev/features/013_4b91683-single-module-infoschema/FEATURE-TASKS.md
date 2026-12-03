# Catalog feature implementation tasks

## Phase 10. Catalog backing for the information schema

### Milestone 10.1. Named catalog and companion activation

- [x] T-044 — Register and verify named catalog instances

  Begin after the accepted preparation is published on `main`, implementation is authorized, and Phase 10 tracking is read back. In [`src/infoschema.c`](../../../../src/infoschema.c), register `pragma_schema` inside `infoschemaInit` and implement a read-only innocuous named catalog per the [component design](FEATURE_DECOMPOSITION.md) and [contract](FEATURE-SPEC.md#named-catalog-instances). Verify registration under both startup policies. Extend the existing catalog and native registration tests for omitted, bare NULL, blank, explicit, and quoted source names, malformed or extra arguments, missing sources, live rows and native rowids, independent scans, write rejection, and authorized reads after a denied scan. Check that the existing shortcuts keep their registrations and that the module inventory reflects the single new module.

  Verification. Both custom GCC builds passed 113 pytest cases. The new cases exercise named instances, source selection, schema availability, SQL authorization, and cursor behavior.

- [x] T-045 — Back the main catalog view with the named instance

  Depends on T-044. Assemble the common activation DDL with `infoschemaCreateSchemaSql`, installing the companion's `_catalog` before the existing view builder's output. Point the ownership-marked `main_schema` definition at the companion-local source described by the [activation contract](FEATURE-SPEC.md#companion-activation). Compare the default and custom-prefix views against the native query under both trust settings. Cover explicit activation with startup skipped, automatic activation, read-only main, recreation and reset, caller transaction and savepoint rollback, and denied creation of the table or a view. Check the existing companion and `is__*` consumers, update runnable README examples, and record the composed milestone review and evidence.

  Verification. Both custom GCC configurations passed 114 tests. See [the milestone report](10.1.md).

### Milestone 10.2. Phase review and release

- [x] T-046 — Verify the catalog phase and prepare the release

  Depends on T-045 and verified closure of Milestone 10.1. Review the combined code against [the plan](FEATURE-PLAN.md) and SQL contract. Run the full suite with the custom GCC and MSVC builds, with automatic activation enabled and compiled out, at both pytest roots and with the root README omitted. Record the tested commit, SQLite source ID, runtime artifacts, interpreter and results. Incorporate the accepted scope into the current product documents and prepare the verified source and checksum for release from the integrated branch. Resolve blocking findings before closing the phase.
