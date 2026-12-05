# SQLite Info Schema implementation tasks

Follow the delivery boundaries in [PLAN.md](PLAN.md), the acceptance contracts in [SPEC.md](SPEC.md), and the owners in [layout.md](layout.md).

## Phase 1 — Full catalog reflection

- [ ] Phase 1 — Full catalog reflection
    - [ ] Milestone 1.1 — Built-in catalog access
        - [ ] T-064 — Stage the custom SQLite source and dispatcher
            Use the MSVC and GCC hooks in the [build layout](layout.md#build-inputs-and-outputs). Stage the source, enable its feature define, and confirm the generated dispatcher calls the Info Schema initializer. Verify the selected shell and loaded application library use the intended build.
        - [ ] T-065 — Expose the default full catalog
            Depends on T-064.
            Register the single module and wire its read-only innocuous constructor and result cursor in the [extension source](../../src/infoschema.c). Compare the five visible columns and native rowids with main.sqlite_schema in the custom shell and application.
        - [ ] T-066 — Verify the catalog cursor and direct consumer
            Depends on T-064, T-065.
            Exercise independent scans, early close, and representative prepare and step errors through the [callback contract](DECOMPOSITION.md#virtual-table-callbacks). Document the direct query in the usage guide and verify a fresh connection can run it.
            Review the whole milestone implementation, run its exit checks and repair blockers. Commit its report at `docs/dev/reports/phases/1/1.1.md` and the updated [handoff](HANDOFF.md) with completion.
    - [ ] Milestone 1.2 — Named and schema-aware full catalogs
        - [ ] T-067 — Implement named full catalogs and schema arguments
            Depends on T-066.
            Implement creation defaults, hidden schema input and safe identifier formatting in the full catalog provider. Compare omitted, NULL, blank, explicit, quoted and unavailable schemas, including named defaults and overrides. [Query contract](SPEC.md#query-and-creation-forms) · [Catalog tests](../../infoschema/tests/test_catalog.py)
        - [ ] T-068 — Verify full catalogs in stored SQL
            Depends on T-067.
            Exercise the eponymous and named providers from stored SQL under both trust settings. Demonstrate transaction visibility, write rejection, authorization failure and a subsequent allowed read. [Provider contract](SPEC.md#providers-and-result-behavior)
            Review the whole milestone implementation, run its exit checks and repair blockers. Commit its report at `docs/dev/reports/phases/1/1.2.md` and the updated [handoff](HANDOFF.md) with completion.
    - [ ] Milestone 1.3 — Phase review
        - [ ] T-069 — Review the full catalog phase
            Depends on T-066, T-068.
            Review the combined dispatcher, module, and catalog path after milestones 1.1 and 1.2 close. Rerun the shell and application probes, catalog acceptance and ownership/error regressions, repair blockers, and record the results.
            Record the phase report in `docs/dev/reports/phases/1/PHASE-REPORT.md` and refresh [HANDOFF.md](HANDOFF.md).

## Phase 2 — Typed catalogs and native inventories

- [ ] Phase 2 — Typed catalogs and native inventories
    - [ ] Milestone 2.1 — Typed catalog providers
        - [ ] T-070 — Deliver schema-aware table and view listings
            Depends on T-069.
            Extend the named provider definitions for tables and views. Check their declared columns, filtering, order, schema overrides, and transaction changes against native catalogs. Begin after Phase 1 is integrated and verified. [Catalog tests](../../infoschema/tests/test_catalog.py)
        - [ ] T-071 — Deliver schema-aware index and trigger listings
            Depends on T-070.
            Add the index and trigger selectors, verify their projected names and definitions, internal-index boundary, and authorization recovery. Confirm all four named selectors keep the same schema argument semantics.
            Review the whole milestone implementation, run its exit checks and repair blockers. Commit its report at `docs/dev/reports/phases/2/2.1.md` and the updated [handoff](HANDOFF.md) with completion.
    - [ ] Milestone 2.2 — Native inventory providers
        - [ ] T-072 — Expose the connection's databases and module registry
            Depends on T-071.
            Add both native PRAGMA selectors and verify complete rows and declarations. Use two connections with different attachments or module registrations and stabilize registry state before comparing results. [Inventory tests](../../infoschema/tests/test_inventories.py)
        - [ ] T-073 — Expose function, collation, and PRAGMA inventories
            Depends on T-072.
            Add the remaining live registration and supported-PRAGMA readers with their native columns and value types. Verify connection-local functions, overloads, and collations as well as native authorization.
        - [ ] T-074 — Expose compile-option names and values
            Depends on T-072, T-073.
            Add the compile-options reader and compare the split text with raw native rows. Exercise option suffix handling and confirm all inventory selectors are read-only and accept zero query arguments. [Provider contract](SPEC.md#providers-and-result-behavior)
            Review the whole milestone implementation, run its exit checks and repair blockers. Commit its report at `docs/dev/reports/phases/2/2.2.md` and the updated [handoff](HANDOFF.md) with completion.
    - [ ] Milestone 2.3 — Phase review
        - [ ] T-075 — Review the typed catalog and inventory phase
            Depends on T-071, T-074.
            After milestones 2.1 and 2.2 close, review shared selector dispatch, read-only and trust behavior, cursor reuse, and full catalog regressions. Run the combined named-provider checks and repair blockers before recording the phase result.
            Record the phase report in `docs/dev/reports/phases/2/PHASE-REPORT.md` and refresh [HANDOFF.md](HANDOFF.md).

## Phase 3 — Statistics and information schema

- [ ] Phase 3 — Statistics and information schema
    - [ ] Milestone 3.1 — Schema-aware statistics
        - [ ] T-076 — Build the schema-aware statistics result
            Depends on T-075.
            In the [extension source](../../src/infoschema.c), bind selected headers and journal mode and count catalog, inventory and distinct function rows. Start after Phase 2 is integrated and verified. Compare the sixteen ordered measurements with the [reference](spec/shortcuts.md#stats).
        - [ ] T-077 — Qualify statistics across schemas and failures
            Depends on T-076.
            Exercise different database settings and metadata on the same connection, hidden input defaults and overrides, authorizer errors, application object shadowing, and rollback. Verify storage classes and module counts. [Statistics tests](../../infoschema/tests/test_stats.py)
            Review the whole milestone implementation, run its exit checks and repair blockers. Commit its report at `docs/dev/reports/phases/3/3.1.md` and the updated [handoff](HANDOFF.md) with completion.
    - [ ] Milestone 3.2 — Activated information schema
        - [ ] T-078 — Create the complete companion schema
            Depends on T-077.
            Create a private writable attachment with a config table, fourteen view sources, an individual column metadata helper, and fourteen public views. Verify view results, table and view metadata, native column metadata and table and view column listings across schemas, fixed helper names, and literal view prefix behavior under both trust settings. [Companion mapping](SPEC.md#companion-views)
        - [ ] T-079 — Add manual and automatic activation
            Depends on T-078.
            Register the three DIRECTONLY isa arities, validate the inputs, and share the activator between SQL and connection open. Implement both startup opt-outs, verify that repeated activation on an owned attachment is a no-op, and ensure manual creation is available.
        - [ ] T-080 — Qualify attachment lifecycle and recovery
            Depends on T-078, T-079.
            Exercise read-only main, alias conflicts, external detachment, open caller transactions and savepoints, setup failure, and failed cleanup. Verify the caller's attachments and transaction boundaries. Verify config validation and replacement, transactional table and index system-name filtering, and stats counts from the four catalog helpers. Verify that public schema-aware views use main. [Activation tests](../../infoschema/tests/test_activation.py)
            Review the whole milestone implementation, run its exit checks and repair blockers. Commit its report at `docs/dev/reports/phases/3/3.2.md` and the updated [handoff](HANDOFF.md) with completion.
    - [ ] Milestone 3.3 — Consumer and release candidate verification
        - [ ] T-081 — Verify shell and persistent application consumers
            Depends on T-080.
            Run the complete shell and library comparisons, persisted view and trigger checks after reopen, native cursor, fault and read-only probes, and README examples. Exercise both activation configurations and pytest roots. Record the loaded library, source ID, results and any native platform limits. [Integration tests](../../infoschema/tests/test_surface.py) · [Native checks](../../infoschema/tests/test_cursor.py)
        - [ ] T-082 — Prepare and verify the release candidate
            Depends on T-081.
            Prepare VERSION and release notes and package the tracked source and checksum. Exercise rejection of a version-bearing filename, regenerate from the reviewed source, and check the exact two basenames and payloads. [Versioning guidance](../../AGENTS.md#versioning-and-releases)
            Review the whole milestone implementation, run its exit checks and repair blockers. Commit its report at `docs/dev/reports/phases/3/3.3.md` and the updated [handoff](HANDOFF.md) with completion.
    - [ ] Milestone 3.4 — Phase review
        - [ ] T-083 — Review the complete information schema delivery
            Depends on T-077, T-080, T-082.
            After milestones 3.1, 3.2 and 3.3 close, review the combined SQL and activation contracts, rerun applicable regressions, resolve blockers, and verify the release candidate. Aggregate unresolved eligible TODOs in the final implementation report. After verified phase integration, publish an authorized release from the exact target commit and read back its tag and assets.
            Record the phase report in `docs/dev/reports/phases/3/PHASE-REPORT.md` and refresh [HANDOFF.md](HANDOFF.md).
            Record the final implementation report at `docs/dev/reports/IMPLEMENTATION-REPORT.md`.
