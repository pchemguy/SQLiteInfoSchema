# SQLite Info Schema implementation tasks

The current shell query is `SELECT * FROM information_schema.functions` after companion activation. The completed tasks below retain the SQL names used when their checks ran. T-003 supplies the build and demonstration recipe. The [delivery plan](PLAN.md) defines the phase exits. The [layout](layout.md) assigns source and test locations, the [decomposition](DECOMPOSITION.md) defines the C ownership rules, and the [specification](SPEC.md) and [reference SQL](spec/shortcuts.md) define acceptance.

Before work on each eligible phase, verify its GitHub phase label, milestones, and task issues by readback. Each issue must have its phase label and its parent milestone. An unverified association blocks implementation of that phase. Later phases start from the verified integration of their predecessor. The implementation range is selected separately.

Each delivery milestone assigns its exit to a named task below. That task reviews the whole milestone's code, runs the relevant integration and regression checks, fixes blockers, and commits its report and the updated [handoff](HANDOFF.md). After the delivery milestones close, the phase review checks their combined behavior on the phase branch, repairs blockers, and records the result. After the review issue and its milestone close, integrate the phase and verify the merged build before activating a subsequent phase. Report links identify the files those tasks will produce.

## Phase 1 — Function discovery

- [x] Phase 1 — Function discovery
    - [x] Milestone 1.1 — Built-in function listing
        - [x] T-001 — Stage the local extension in the custom build
            Use the root MSVC preset and `sqlite_ext_infoschema.bat` hook to stage [src/infoschema.c](../../src/infoschema.c). Check the feature define, generated dispatcher call, shell, and library together. On a GCC verification host, use a disposable harness checkout with a local-source hook. Record the build invocation and SQLite source ID. Document any reusable project helper in `tool/`.
            **Verification.** Built the local source with the GCC bare preset, USE_EXTRAS=1 and SQLITE_ENABLE_PBLOB=0. The generated dispatcher guards sqlite3InfoschemaInit(db) with SQLITE_ENABLE_INFOSCHEMA. Both the fresh CLI and a new libsqlite3 connection reported EXTRA_AUTOEXT and source ef847c8d80ea58f86774b432f78a0bcd4a322a72555526876a3cf07d0019c6dd (SQLite 3.55.0).
        - [x] T-002 — Make the function list queryable on a fresh connection
            After T-001, implement the immutable `funcs` definition, shared `sqlite3_module`, connected table, and cursor in `src/infoschema.c`. Declare the six untyped columns, leave `xCreate` and `xUpdate` unset, and register the working definition inside `infoschemaInit`. Return its result through the existing dispatcher entry point. A fresh shell connection must return the native six-column projection. Exercise one-based row IDs, a full scan, an outer filter, and early finalization. Each cursor owns its backing statement and forwards SQLite values with their storage classes.
            **Verification.** Fresh CLI scans returned all 263 native six-column rows with matching multiplicities and key order. The scan range was 1..263, filtering found the one-argument abs function, and LIMIT finalized after two rows.
        - [x] T-003 — Verify and document the first shell example
            After T-001 and T-002, add the build, fresh-shell invocation, and short and long function queries to the root README. Check every row against the native list, allowing ties on the specified keys and retaining their multiplicities. Confirm the module is registered and adds no stored schema objects. Record the working example for the maintainer's assessment. Own the milestone exit and its [report](reports/phases/1/1.1.md).
            **Verification.** Ran both README function queries in a single fresh shell. All 263 rows matched by multiplicity, the specified sort keys were ordered, funcs appeared in the registry, and main and temp contained zero matching objects.
    - [x] Milestone 1.2 — Function discovery in applications
        - [x] T-004 — Connect pytest to the built SQLite library
            After T-003, establish the application connection fixture in `infoschema/tests/` and document how to run it. On Linux, reuse an environment verified against the current build or follow the [GCC/Conda setup](https://github.com/pchemguy/SQLite-ICU-MinGW/tree/master/Current/GCC). In a disposable GCC harness, add a `sqlite_ext_*.sh` hook that passes this checkout's absolute `src/infoschema.c` path and the macro `INFOSCHEMA` to `add_source`. In that prepared harness, `./sqlite_build_conda.sh --preset full` enables project hooks and installs the build in the selected output root. The wrapper checks the mapped library in a fresh prefix Python and compares it byte for byte with the build. From the Info Schema repository root, invoke that environment's Python by absolute path with `-m pytest -c infoschema/pytest.ini infoschema/tests`. On Windows use the project Python environment and verify the loaded custom DLL. In either case, record the interpreter, loaded library, and source ID, then require `SELECT * FROM funcs` to work on a fresh application connection.
            **Verification.** The upstream GCC/Conda wrapper built the Info Schema preset and verified the installed library byte for byte. Python 3.14.10 at out/conda/bin/python mapped out/conda/lib/libsqlite3.so.3.54.1, reporting SQLite 3.55.0, source ef847c8d80ea58f86774b432f78a0bcd4a322a72555526876a3cf07d0019c6dd. The fresh Python connection passed the funcs probe.
        - [x] T-005 — Check the SQL interface on two application connections
            After T-004, add pytest cases for two arities of one function registered on just one handle. Compare declarations, rows, multiplicities, and filter, join, aggregate, limit, and explicit sort results. Distinguish `narg = 1` from `narg = '1'`. Exercise rejected arguments, inserts, updates, deletes, and explicit module creation. Check that failed operations preserve both data and schema and that a stored object named `funcs` resolves normally.
            **Verification.** Compared function registrations on two handles, including two local arities, all six declarations, row multiplicities and runtime affinities. Aggregation, join, sorting, LIMIT, five rejected operations and stored-name shadowing passed. 11 passed in 0.05s.
        - [x] T-006 — Verify cursor restart and early close
            After T-004, exercise interleaved scans and restart of a single cursor. Verify the old statement is finalized before a replacement is prepared, row numbering starts again at one, closing one scan preserves the other, and finalizing the callers permits a normal connection close. Keep SQL checks with pytest and any necessary lifetime instrumentation under `infoschema/tests/native/`.
            **Verification.** A native probe observed the old backing statement gone at replacement prepare, the same cursor restarting at row 1, and zero live statements before sqlite3_close. Interleaved native and SQL scans continued independently after early close. 13 passed in 0.13s.
        - [x] T-007 — Exercise failure propagation and recovery
            After T-004, use private test fixtures for a refused registration, failed allocation, and backing prepare and step errors. Check that the original result reaches the dispatcher or caller, including `SQLITE_NOMEM`, and that cleanup permits a subsequent healthy scan. Repair any faulty callback or initializer path in `src/infoschema.c`. Keep instrumentation out of the production interface.
            **Verification.** Private fault injection returned SQLITE_BUSY through the generated dispatcher, SQLITE_NOMEM from both allocators, SQLITE_AUTH at backing prepare and SQLITE_IOERR on first and later backing steps. The SQL caller observed the codes, no prepared statements leaked, and a subsequent healthy scan and normal connection close succeeded. 14 passed in 0.26s.
        - [x] T-008 — Review application function discovery
            After T-004, T-005, T-006, and T-007, review the application, cursor, and failure paths together. Rerun the shell example and pytest on the verified build. Own the milestone exit and its [report](reports/phases/1/1.2.md).
            **Verification.** Reran the verified Conda suite (14 passed) and the fresh CLI comparison (263 rows). SQL access, native cursor ownership, failure codes, and post-error recovery passed together.
    - [x] Milestone 1.3 — Phase review
        - [x] T-009 — Review the function discovery build
            After T-003 and T-008 and closure of milestones 1.1 and 1.2, verify immediate access on two fresh connections, schema integrity, cleanup, and the README examples in the combined phase build. Record the [phase report](reports/phases/1/PHASE-REPORT.md) and handoff.
            **Verification.** Two fresh application handles and two separate shell sessions exposed funcs without setup. The combined build passed the 14 application/native tests, reference comparison, empty catalog and cleanup checks.

## Phase 2 — Connection and build inventories

- [x] Phase 2 — Connection and build inventories
    - [x] Milestone 2.1 — Open databases
        - [x] T-010 — Expose the current connection's database list
            After T-009, add the `databases` definition in `src/infoschema.c`. Use the existing registration and scan path. Compare `seq`, `name`, and `file`, their declarations, and native row order against `pragma_database_list` on the same handle.
            **Verification.** Added the databases shortcut and checked its three untyped columns, file values and native order. 15 passed in 0.29s.
        - [x] T-011 — Verify temporary and attached database visibility
            After T-010, create a temporary table, attach a database, and detach it on one of two connections. Compare each new scan with its native list and check that the other handle keeps its own inventory. Add the attachment example to the README. Own the milestone exit and its [report](reports/phases/2/2.1.md).
            **Verification.** The temporary and attached databases appeared only on the modified connection. Detaching removed aux from its next scan and both handles matched their native lists. 16 passed in 0.21s.
    - [x] Milestone 2.2 — Collations, modules, and PRAGMAs
        - [x] T-012 — Expose collation and PRAGMA inventories
            After T-011, add `colls` and `pragmas` definitions and their SQL tests. Verify native untyped columns and the specified ordering. Register a collation on one connection and confirm it is visible only there.
            **Verification.** colls and pragmas matched their native rows and plain scan orders, with untyped columns. A custom collation appeared only on the handle where it was registered. 17 passed in 0.19s.
        - [x] T-013 — Expose the live module registry
            After T-012, add `mods` and compare it with the native module list in name order. Prepare the relevant PRAGMA references first so both measurements see the same registered modules. Check that all five delivered shortcut names appear.
            **Verification.** After preparing the native module PRAGMA, mods matched its name-ordered registry, including all five delivered shortcut names. 18 passed in 0.26s.
        - [x] T-014 — Verify that registration stops at the first failure
            After T-012 and T-013, extend the private registration fixture to succeed on an initial call, fail on an interior call, and observe that later calls are skipped. Verify the same SQLite code reaches the dispatcher. Recheck the five genuine registrations on a healthy new handle and document the registry examples. Own the milestone exit and its [report](reports/phases/2/2.2.md).
            **Verification.** The generated dispatcher stopped on registration call two with SQLITE_BUSY and made no third call. The healthy path registered every current definition, and the fresh CLI inventory contained all five shortcuts. 18 passed in 0.22s.
    - [x] Milestone 2.3 — Compile options
        - [x] T-015 — Expose compile-option names and values
            After T-014, implement `comps` as a fixed definition with two untyped columns. Compare every option in the running build with its raw native entry. Check name ordering, text values, and splitting at the first equals sign.
            **Verification.** All raw PRAGMA compile_options entries matched the comps names and text suffixes in name order, including bare flags, and both columns were untyped. 19 passed in 0.21s.
        - [x] T-016 — Verify option values the current build may omit
            After T-015, exercise the delivered splitting expression with controlled bare flags, empty suffixes, embedded quotes, and additional equals signs. Assert the exact name/value pairs and document a real compile-option example. Own the milestone exit and its [report](reports/phases/2/2.3.md).
            **Verification.** Ran the delivered query against controlled bare, empty, quoted and repeated-equals inputs. Every complete suffix matched. The README query returned EXTRA_AUTOEXT and THREADSAFE. 20 passed in 0.21s.
    - [x] Milestone 2.4 — Phase review
        - [x] T-017 — Review the six inventories together
            After T-011, T-014, and T-016 and closure of milestones 2.1–2.3, compare all six shortcuts on the combined phase build. Repeat the two-connection shell and application checks with attachments and local registrations. Record the [phase report](reports/phases/2/PHASE-REPORT.md) and handoff.
            **Verification.** All six native inventories matched on two connections, including overloads, a local collation and an attachment. The two-handle shell probe saw a lazily registered PRAGMA module and aux only on the first handle. 21 passed in 0.23s.

## Phase 3 — Main-schema objects

- [x] Phase 3 — Main-schema objects
    - [x] Milestone 3.1 — Tables and views
        - [x] T-018 — List main tables with their stored DDL
            After T-017, add `tables` and its reusable table-selection predicate in `src/infoschema.c`. Check TEXT declarations, stored SQL, name order, and an empty main database. In the populated fixture include `sqliteXdemo` and exclude `sqlite_sequence`.
            **Verification.** Compared empty and populated main table lists, TEXT declarations and stored DDL. The literal-prefix predicate included sqliteXdemo and excluded the existing sqlite_sequence. 23 passed in 0.21s.
        - [x] T-019 — List views visible in the main transaction
            After T-018, add `views` and the shared main-view predicate. In pytest, compare both listings against `main.sqlite_schema` with same-named objects in temp and an attached database. Check a new scan after uncommitted DDL and again after rollback.
            **Verification.** Main table and view DDL matched the native catalog with conflicting names in temp and aux. New scans observed uncommitted main DDL and its rollback. 24 passed in 0.21s.
        - [x] T-020 — Check catalog row IDs and independent scans
            After T-018 and T-019, verify a self-join on `tables.rowid`, interleave scans and close one early. In the two-table fixture, filtering for `widget` must retain row ID 2. Document an example showing which schema is inspected. Own the milestone exit and its [report](reports/phases/3/3.1.md).
            **Verification.** The two-table fixture retained row ID 2 for widget under filtering. A rowid self-join matched once per table and an interleaved scan continued after its peer closed. 25 passed in 0.30s.
    - [x] Milestone 3.2 — Indexes and triggers
        - [x] T-021 — List explicit and automatic main indexes
            After T-020, add `indexes` and the reusable main-index predicate. Check `name`, `tbl_name`, and `sql` in table/name order. Cover an explicit index with creation SQL and a catalogued constraint index with SQL NULL.
            **Verification.** Indexes matched main.sqlite_schema in table/name order, including the explicit definition and an automatic constraint index with SQL NULL. Verified all three TEXT declarations. 26 passed in 0.24s.
        - [x] T-022 — List the main database's trigger definitions
            After T-021, add `triggers` and the shared main-trigger predicate. Check TEXT declarations, name order, and actual stored trigger DDL. Add same-named objects in other schemas and confirm neither index nor trigger rows leak into the main listings.
            **Verification.** The trigger listing returned the main trigger's exact stored SQL with two TEXT columns. Same-named temp and aux triggers and indexes stayed outside both listings. 27 passed in 0.26s.
        - [x] T-023 — Verify catalog-read errors and recovery
            After T-021 and T-022, deny a backing catalog read and observe the error at the SQL caller. Restore access and compare a new scan with the main catalog. Verify all four listings on the populated fixture and add index and trigger examples to the README. Own the milestone exit and its [report](reports/phases/3/3.2.md).
            **Verification.** Denied main catalog reads in each of the four backing queries. Every SQL caller received SQLITE_AUTH, and a fresh scan after restoring access returned the original rows. 31 passed in 0.27s.
    - [x] Milestone 3.3 — Phase review
        - [x] T-024 — Review the ten detail listings together
            After T-020 and T-023 and closure of milestones 3.1 and 3.2, compare all ten shortcuts with their reference queries. The four main listings must contain two tables, one view, two indexes, and one trigger in the specification fixture. Rerun earlier inventory checks with the same attachments. Record the [phase report](reports/phases/3/PHASE-REPORT.md) and handoff.
            **Verification.** All ten shortcuts matched the reference SQL in both the built CLI and Conda Python. Main catalog counts were 2 tables, 1 view, 2 indexes and 1 trigger with temp and aux attached. 33 passed in 0.31s.

## Phase 4 — Database statistics

- [x] Phase 4 — Database statistics
    - [x] Milestone 4.1 — Connection statistics
        - [x] T-025 — Deliver all sixteen statistics in one definition
            After T-024, add `stats` in `src/infoschema.c` and register it through `infoschemaInit`. Read the native sources and reuse all four catalog predicates. Verify exactly sixteen rows in reference order with only untyped `name` and `value` exposed. Check every value, including the three text and thirteen integer storage classes.
            **Verification.** All sixteen statistics matched the native reference in the specified order. Verified two untyped columns, one-based row IDs and the three TEXT and thirteen INTEGER values. The four catalog counts share their listing predicates. 34 passed in 0.26s.
        - [x] T-026 — Verify main settings and connection-local counts
            After T-025, use file-backed main and attached databases with different header values and journal modes. Check the version, source ID, main settings, native row counts, and distinct function names on each handle. Two arities of a new function add just one to `function_count`. Compare `module_count` after both scans' PRAGMA modules have been registered.
            **Verification.** File-backed main and attached databases had distinct header fields and journal modes. Both handles matched native measurements, two local arities added one distinct function, and only that connection gained a collation. 35 passed in 0.35s.
        - [x] T-027 — Reconcile statistics with the detail listings
            After T-025 and T-026, compare the four counts on empty and populated main catalogs, including catalog changes followed by rollback. Check that shadowing a shortcut with a stored object cannot redirect a native measurement. Document the statistic keys and an example joining or filtering the result. Own the milestone exit and its [report](reports/phases/4/4.1.md).
            **Verification.** All four object counts agreed with detail scans when empty, populated, after uncommitted DDL and after rollback. Shadowing all ten detail shortcuts with temporary tables left the native statistics intact. 37 passed in 0.37s.
    - [x] Milestone 4.2 — Phase review
        - [x] T-028 — Verify the complete SQL surface
            After T-027 and closure of milestone 4.1, run the complete specification on the combined custom shell and library. On two fresh connections check all eleven names in `pragma_module_list` and confirm their registration adds no rows to the main or temporary catalog. Verify read-only behavior, reference rows and types, transaction visibility, cursor lifetime, and error recovery. Run the documented shell and Python examples. Publish the [phase report](reports/phases/4/PHASE-REPORT.md), [final implementation report](reports/IMPLEMENTATION-REPORT.md), and handoff. Aggregate outstanding non-critical findings with their owners and resolution references.
            **Verification.** All 50 pytest checks passed on both the Info Schema-only and full ICU-enabled GCC builds. Two fresh handles exposed eleven read-only modules with empty catalogs, every shortcut matched its reference, and the README shell/Python examples ran. The standalone source also loaded into SQLite 3.46.1. Native Windows verification is tracked in #38.

## Phase 5 — Stored-schema reflection

- [x] Phase 5 — Stored-schema reflection
    - [x] Milestone 5.1 — Stored-schema access
        - [x] T-029 — Configure the shared virtual-table constructor
            After T-028, apply the innocuous option in the shared xConnect, propagate the original configuration error, and retain ownership until success. Exercise the option, injected failure and healthy retry in the existing native callback probe. Check the custom SQLite runtime and earlier regressions.
            **Verification.** The new native callback assertion failed on the released constructor, then passed with the configuration call. An injected SQLITE_AUTH returned through xConnect with an empty output pointer, followed by a successful retry. All 50 existing tests passed on the rebuilt custom SQLite 3.55.0, and a stored view read the registered abs function with trusted_schema off.
        - [x] T-030 — Verify stored and attached SQL consumers
            After T-029, verify all public shortcuts through reopened persistent views and firing triggers and through caller-created in-memory info_schema views at both trust settings. Compare actual rows and connection-local behavior, test an authorizer denial and recovery, document the usage and record the 5.1 milestone review.
            **Verification.** All eleven tables matched the same-connection reference through reopened views, firing triggers and attached companion views at both trust settings. Catalog denials reached both direct and stored reads and recovered. The root and nested pytest runs each passed 72 tests. [Milestone review](features/001_335f2a9-innocuous-vtables/5.1.md)
    - [x] Milestone 5.2 — Phase review
        - [x] T-031 — Review and integrate stored-schema reflection
            After T-030 and closure of milestone 5.1, review and run the complete custom-build suite, reconcile the main contracts and tasks, archive accepted feature sources, record the phase and final reports and prepare v0.5.0 release notes and checked source assets. Release publication follows the verified main merge.
            **Verification.** Linux GCC and native Windows MSVC each passed 72 tests from both pytest roots. The missing-README layout passed 71 with one skip on each platform. Checked the unchanged query definitions, original error handling, package hash and asset naming gate. [Phase review](features/001_335f2a9-innocuous-vtables/PHASE-REPORT.md) and [implementation report](features/001_335f2a9-innocuous-vtables/IMPLEMENTATION-REPORT.md).

## Phase 6 — Prefixed SQL names

- [x] Phase 6 — Prefixed SQL names
    - [x] Milestone 6.1 — SQL rename and migration
        - [x] T-032 — Rename all registrations and their existing SQL consumers
            Depends on T-031 and Phase 6 activation. Apply the eleven mappings to the public `zName` strings. Update the independent SQL reference headings, fixture probe, comparison keys, runtime and shell queries, stored/attached consumers, current README examples and contributor probe in the same change. Preserve the native SQL blocks, declarations, function-tie comparison and private test-module identities. In the existing shadowing tests, use the new names when the fixture is meant to shadow an Info Schema module and retain the TEMP `pragma_compile_options` substitution.
            **Verify** the complete existing suite with the rebuilt custom library and shell. Check the registry and scan each new name, compare results with the native SQL on each handle, and execute the README SQL and Python examples. Include both pytest roots and the existing per-name cases under both trust settings. Record the library path and source ID.
            **Verification.** The updated fresh-handle probe failed on v0.5.0 with `no such table: is_funcs`. On the rebuilt GCC/Conda SQLite 3.55.0, both pytest roots passed all 72 cases, including the native shell and README examples. The fixture verified the mapped `out/conda/lib/libsqlite3.so.3.54.1` against the build. SQLite source ID begins `2026-12-01 12:28:04 11e29bab47977168`. Removing the prefix from the eleven registration strings and reference headings reproduced those two v0.5.0 files byte for byte. Both C compilation modes passed warning-as-error syntax checks.
        - [x] T-033 — Verify name retirement and document the stored-SQL upgrade
            Depends on T-032. Add targeted regression coverage for the exact old/new registry intersection on two new handles, zero-argument scans, all retired names on clean handles, an application table using an old name, and recovery after an application table shadows a prefixed name. Exercise a file containing an old-name view and trigger. Verify the definitions on reopen, the failed view read and firing trigger, then transactional replacement and successful use after another reopen. For example, migrate a view and trigger that read `funcs` while keeping an ordinary `tables` table and its data. Document how callers identify intended references, update client SQL and recreate their own views and triggers. Show how an attached companion view can keep its own name.
            **Milestone exit.** Review the whole 6.1 diff, fix any regressions and run the [acceptance checks](features/002_c0633ee-is-vtable-prefix/FEATURE-SPEC.md#acceptance). Verify the migration demonstration alongside the eleven native comparisons and stored/attached cases at both trust settings. Record outcomes, actual environments and the maintainer’s decision when given in `docs/dev/features/002_c0633ee-is-vtable-prefix/6.1.md` and update [HANDOFF.md](HANDOFF.md).
            **Verification.** All 74 tests passed from both pytest roots on the custom Linux build. The real v0.5.0 file and the self-contained regression both exercised missing legacy reads, firing triggers and successful transactional migration at both trust settings. [Milestone review](features/002_c0633ee-is-vtable-prefix/6.1.md)
    - [x] Milestone 6.2 — Phase review
        - [x] T-034 — Review Phase 6 and prepare the v0.6.0 release
            Depends on T-033 and verified completion and closure of milestone 6.1. Review the combined change, fix blockers, and run the complete custom-build suite from both pytest roots. Check Linux GCC/Conda, Windows MSVC, and the supported workspace without a root README using the [build and pytest guide](../../tool/README.md#run-pytest-with-the-custom-library). Record which source, shell and mapped library were exercised. Reconcile current project contracts, phase/task evidence and archive links, preserving the results recorded for earlier versions.
            **Phase and release exit.** Set `VERSION` to `0.6.0` and prepare `RELEASE-NOTES.md` with the breaking name map and upgrade procedure. Verify `infoschema.c` matches the tracked source and `infoschema.c.sha256` verifies it, and check both asset names. Record phase results and any follow-up in `PHASE-REPORT.md` and `IMPLEMENTATION-REPORT.md` in the same campaign archive as the milestone report. After verified integration into `main`, publish tag and release `v0.6.0` from the integrated source, confirm the tag, release notes and assets, and reconcile tracking and handoff.
            **Verification.** Linux GCC and native Windows MSVC each passed 74 tests from both pytest roots. Each minimal build layout passed 73 with only the README example skipped. Verified the source checksum, release inventory and the current project contracts. [Phase review](features/002_c0633ee-is-vtable-prefix/PHASE-REPORT.md) and [implementation report](features/002_c0633ee-is-vtable-prefix/IMPLEMENTATION-REPORT.md).

## Phase 7 — Main schema catalog

- [x] Phase 7 — Main schema catalog
    - [x] Milestone 7.1 — Main catalog access
        - [x] T-035 — Register the main catalog first and update its immediate consumers
            Depends on T-034, the verified preparation merge, implementation authorization, and readback of Phase 7 tracking. Add the first immutable definition in [src/infoschema.c](../../src/infoschema.c) with the exact public name, five-column declaration and approved backing query. Add its independent [native SQL reference](spec/shortcuts.md). Include the new module in shell, full-surface, read-only and stored-SQL comparisons, keeping the narrower catalog-count membership. Expect the unprefixed spelling on two fresh handles and reject the unintended alias. In both native fixtures select the populated `is_funcs` definition by identity.
            **Verify** the first attempted registration by name, the exact order of the successful calls, the original error and only one attempt on first-call failure, and the existing later failure and retry. Compare new and existing names and queries on the rebuilt custom library and shell, including zero-argument scans and the absence of registration-created schema rows. Run existing cursor/fault and consumer tests and record the actual library and source ID. A build at the predecessor should lack the new public name.
            **Verification.** On v0.6.0 the first attempted registration and the fresh-handle registry checks both failed as expected. With the new definition, both GCC/Conda pytest roots passed all 77 cases, including direct, stored and shell comparisons and both native probes. The SQLite 3.55.0 shell returned zero rows on an empty main. Python mapped the rebuilt prefix library `libsqlite3.so.3.54.1`; its SQLite source ID begins `2026-12-01 12:28:04 11e29bab47977168`. Both C compilation modes passed warning-as-error syntax checks.
        - [x] T-036 — Verify catalog identity, scope and stored SQL
            Depends on T-035. Use the existing mixed [catalog fixture](../../infoschema/tests/catalog.sql) to compare ordered tuples, the five column declarations and storage classes. Identify source rowids from the native query, including the first index whose rowid differs from its scan position. Verify a qualified rowid predicate, reversed outer order and a join to the native catalog. Test an empty main, the literal-underscore name boundary, excluded internal objects, same-named objects in other schemas, uncommitted DDL and rollback. Preserve the existing automatic-index row with null SQL in `is_indexes` and the four type-specific counts.
            **Verify consumers** with a reopened main view, a firing trigger, and a caller-created attached companion view at both trust settings. Cover ordinary object-name precedence, refused arguments and writes, denied direct and stored catalog reads, and recovery after access is restored. Add a runnable [README](../../README.md) example showing the unprefixed name and explaining the source rowid. Recheck the established registry, statistics and shadowing regressions.
            **Milestone exit.** Review the entire 7.1 change against the [acceptance criteria](features/003_47cded7-main-sqlite-schema/FEATURE-SPEC.md#acceptance-on-the-custom-build). Repair and retest blockers. Record the demonstration, test environment, results and any remaining follow-up in `docs/dev/features/003_47cded7-main-sqlite-schema/7.1.md`. Update the [handoff](HANDOFF.md) and verify milestone closure.
            **Verification.** Both Linux pytest roots passed 81 cases on the custom build. The mixed fixture returned catalog rowids `6, 4, 1, 7, 5` in the requested order. Native joins, main-only scope, stored SQL, name shadowing, and denied reads followed by recovery all passed. [Milestone review](features/003_47cded7-main-sqlite-schema/7.1.md)
    - [x] Milestone 7.2 — Phase review
        - [x] T-037 — Review Phase 7 and prepare the v0.7.0 release
            Depends on T-036 and verified closure of 7.1. Review the combined change and rerun the complete suite against the candidate custom shell and Python library, using the [build and pytest guide](../../tool/README.md#run-pytest-with-the-custom-library). Exercise Linux GCC/Conda and native Windows MSVC, both pytest roots and the supported workspace without a root README. Identify the tested revision, interpreter, shell, mapped library and SQLite source ID. Resolve and recheck blockers. Incorporate the accepted public API, rowid exception, plan and task evidence into the live documents and archive the campaign records.
            **Phase and release exit.** Update `VERSION` and `RELEASE-NOTES.md` for v0.7.0. Check the release asset names against the fixed pair `infoschema.c` and `infoschema.c.sha256`. Exercise the filename check on a temporary version-bearing name, then rebuild the correct assets from tracked source and verify the source bytes and checksum. Record the phase review and final implementation results with any follow-ups in `PHASE-REPORT.md` and `IMPLEMENTATION-REPORT.md` alongside the 7.1 report. After verified integration into `main`, publish the matching tag and GitHub release. Read back the target commit, release notes, assets and checksum, and reconcile tracking and handoff.
            **Verification.** Linux GCC and native Windows x64 MSVC each passed 81 tests from both pytest roots. The missing-README layout passed 80 with the single expected skip on both platforms. Verified the version, exact source/checksum filenames and bytes, and package naming checks. [Phase review](features/003_47cded7-main-sqlite-schema/PHASE-REPORT.md) and [implementation report](features/003_47cded7-main-sqlite-schema/IMPLEMENTATION-REPORT.md).

## Phase 8 — Information schema activation

- [x] Phase 8 — Information schema activation
    - [x] Milestone 8.1 — Activate and configure the information schema
        - [x] T-038 — Implement explicit activation and connection-local state
            Depends on T-037, approved preparation integrated into `main`, implementation authorization, and readback of Phase 8 tracking. Implement the shared C routine before `infoschemaInit` and register the three DIRECTONLY arities. Resolve the saved values, validate inputs, create the view, and implement replacement, reset, ownership, autocommit and error cleanup per the specification. Keep the native catalog registration first.
            **Verify** failure before the new SQL entry point exists, then exercise the arity, argument and error tests on the rebuilt custom library. Compare the view to the same-connection native projection at both trust settings. Cover repeated calls, changes, collision, external reattachment, detach denial, cleanup, transaction boundaries, retry and connection isolation. Check that stored views and triggers cannot invoke `isa`.
            **Verification.** All nine initial activation cases failed against the released built-in extension because `isa` was absent. The GCC/Conda custom SQLite 3.55.0 build passed 92 tests at both pytest roots, with two additional checks for attachment inventory shadowing and cleanup denial. The attachment lookup uses native `PRAGMA database_list` to avoid a stored name shadowing the table-valued form. The shell returned success and the default companion view on explicit activation. The running SQLite source ID starts `2026-12-01 22:23:33 f39db0687e78bd8`.
        - [x] T-039 — Apply default startup activation and verify the opt-outs
            Depends on T-038. Add the guarded startup call to the existing initializer after registrations. Implement the per-open process environment check on Linux and Windows. Document the compile definition and runtime switch and add the runnable README examples. Reconcile only the prior fixtures that need a bare main connection. Verify the default attachment and additional function against the live metadata inventories.
            **Verify** default activation with the variable unset or empty, runtime omission with a nonempty value, changes between opens in one process, and the compile-omitted build. Confirm explicit calls still work with either opt-out. Observe an injected startup failure through the actual custom dispatcher and verify its original SQLite result and recoverable state. Run both pytest roots and the shell on the rebuilt artifacts.
            **Milestone exit.** Review the whole 8.1 change against the [specification](features/004_3359bce-information-schema-activation/FEATURE-SPEC.md#acceptance). Repair blockers, demonstrate activation on two handles, record observed results and platforms in `docs/dev/features/004_3359bce-information-schema-activation/8.1.md`, and refresh [HANDOFF.md](HANDOFF.md).
            **Verification.** Both default and compile-omitted GCC/Conda builds passed 95 tests from each pytest root. The default build checked the current environment at every open and returned the original `SQLITE_NOTADB` on a corrupt file. The runtime switch and compile omission skipped startup while manual activation still worked. [Milestone review](features/004_3359bce-information-schema-activation/8.1.md)
    - [x] Milestone 8.2 — Phase review
        - [x] T-040 — Review Phase 8 and prepare the v0.8.0 release
            Depends on T-039 and verified closure of 8.1. Review the combined change. Verify custom Linux GCC/Conda and native Windows MSVC, both pytest roots and the supported workspace without a root README using the [build guide](../../tool/README.md#run-pytest-with-the-custom-library). Record the running SQLite source ID, interpreter, shell and mapped library. Reconcile the live project contracts, task evidence and accepted campaign archive.
            **Phase and release exit.** Set `VERSION` to `0.8.0` and document the new default, opt-outs and `isa` in `RELEASE-NOTES.md`. Exercise the release filename check on a temporary version-bearing name, then rebuild and verify the exact `infoschema.c` and `infoschema.c.sha256` pair from tracked source. Record the phase and final implementation reports and refresh the handoff. After verified integration into `main`, publish and read back v0.8.0 and verify the uploaded assets.
            **Verification.** Both default and compile-omitted builds passed 95 cases from both pytest roots on Linux and native Windows x64 MSVC. Without the root README, the tested layouts passed 94 with one expected skip. Reconciled the current contracts, verified the release inventory, negative filename check, source and checksum. [Phase review](features/004_3359bce-information-schema-activation/PHASE-REPORT.md) and [implementation report](features/004_3359bce-information-schema-activation/IMPLEMENTATION-REPORT.md).

## Phase 9 — Information schema inventories

- [x] Phase 9 — Information schema inventories
    - [x] Milestone 9.1 — Inventory views and matching virtual tables
        - [x] T-041 — Rename the public virtual tables
            Depends on accepted preparation published to `main`, implementation authorization and verified Phase 9 tracking. Apply the eleven registration renames and update the existing tests, runtime probes and direct-query examples. Publish the complete migration mapping in the README.
            Verify same-connection results, column metadata, direct and stored queries, and the expected failure for stored SQL still using each old name before migration. Run the existing suites against a custom SQLite rebuild.
            Verification: The custom GCC/Conda build (SQLite source f39db0687e78bd8) passed 102 pytest cases from both pytest roots. The tests verify all eleven registrations and stored view migrations at trusted_schema=OFF. Python mapped the exact candidate library.
        - [x] T-042 — Create the six inventory views during activation
            Depends on T-041. Extend the existing initializer to create the requested views with the saved alias and normalized prefix and the exact names, columns and order in [FEATURE-SPEC.md](features/007_898313b-inventory-views/FEATURE-SPEC.md).
            Verify both trust settings and live inventories, default and custom prefixes, `is__` and `IS__` normalization, and repeated activation using the effective prefix, both opt-outs, reset, external detach and reconstruction inside a savepoint. Verify the complete set survives rollback while caller writes roll back. Deny a later view creation and check error and recovery behavior. Record the 9.1 exit result.
            Verification: Both GCC/Conda variants passed 107 tests at both pytest roots. Six targeted cases demonstrated the missing behavior on the T-041 build. See the [milestone report](features/007_898313b-inventory-views/9.1.md).
    - [x] Milestone 9.2 — Phase review
        - [x] T-043 — Verify Phase 9 and prepare the release
            Depends on T-042 and verified closure of 9.1. Run the custom build and suite across the platform and activation coverage in [FEATURE-PLAN.md](features/007_898313b-inventory-views/FEATURE-PLAN.md). Reconcile live docs and campaign evidence, update `VERSION` and `RELEASE-NOTES.md`, and verify artifact filenames and checksum.
            Integrate the verified phase, tag the exact default-branch release commit, and publish and verify the release.
            Verification: The default and compile-omitted Linux GCC and native Windows MSVC builds each passed 107 tests from both pytest roots. Verified the no-README layout with one expected skip, all 24 activation checks with SQLite debug assertions, and the stable release asset names and checksum. [Phase review](features/007_898313b-inventory-views/PHASE-REPORT.md).

## Phase 10. Catalog backing for the information schema

### Milestone 10.1. Named catalog and companion activation

- [x] T-044 — Register and verify named catalog instances. The read-only module reads the selected schema on the calling connection.
- [x] T-045 — Back the main catalog view with the named instance. Activation installs `_catalog` before the dependent view and preserves ownership, caller transactions, and cleanup. [Milestone verification](features/013_4b91683-single-module-infoschema/10.1.md)

### Milestone 10.2. Phase review and release

- [x] T-046 — Verify the catalog phase and prepare the release. [Phase verification](features/013_4b91683-single-module-infoschema/PHASE-REPORT.md)

## Phase 11. Module inventory backing

### Milestone 11.1. Module inventory instance

- [x] T-047 — Add the native module inventory instance.
- [x] T-048 — Back the companion modules view with the local instance. [Milestone verification](features/016_3d8d587-module-inventory-instance/11.1.md)

### Milestone 11.2. Phase review and release

- [x] T-049 — Verify Phase 11 and prepare v0.13.0. [Phase verification](features/016_3d8d587-module-inventory-instance/PHASE-REPORT.md)

## Phase 12. Native inventory backing

### Milestone 12.1. Inventory instances and views

- [x] T-050 — Add four native inventory instance definitions.
- [x] T-051 — Migrate the four companion inventory views. [Milestone verification](features/017_af16490-inventory-view-backing/12.1.md)

### Milestone 12.2. Phase review and release

- [x] T-052 — Verify Phase 12 and prepare v0.14.0. [Phase verification](features/017_af16490-inventory-view-backing/PHASE-REPORT.md)

## Phase 13. Database inventory backing

### Milestone 13.1. Database instance and view

- [x] T-053 — Add the native database inventory instance.
- [x] T-054 — Back the companion databases view with its local instance. [Milestone verification](features/019_0d98ea3-database-inventory-backing/13.1.md)

### Milestone 13.2. Phase review and release

- [x] T-055 — Verify Phase 13 and prepare v0.15.0. [Phase verification](features/019_0d98ea3-database-inventory-backing/PHASE-REPORT.md)

## Phase 14. Typed catalog backing

### Milestone 14.1. Typed catalog instances and views

- [x] T-056 — Add the schema-aware typed catalog instances.
- [x] T-057 — Migrate the four companion catalog views. [Milestone verification](features/020_816a74c-typed-catalog-backing/14.1.md)

### Milestone 14.2. Phase review and release

- [x] T-058 — Verify Phase 14 and prepare v0.16.0. [Phase verification](features/020_816a74c-typed-catalog-backing/PHASE-REPORT.md)

## Phase 15. Stats backing

### Milestone 15.1. Stats instance and view

- [x] T-059 — Add the schema-aware stats instance.
- [x] T-060 — Migrate the companion stats view. [Milestone verification](features/021_29df7be-stats-backing/15.1.md)

### Milestone 15.2. Phase review and release

- [x] T-061 — Verify Phase 15 and prepare v0.17.0. [Phase verification](features/021_29df7be-stats-backing/PHASE-REPORT.md)

## Phase 16. Shortcut retirement

### Milestone 16.1. Companion-only implementation

- [x] T-062 — Retire shortcut code and migrate the callers. [Milestone verification](features/022_15a9d26-retire-is-shortcuts/16.1.md)

### Milestone 16.2. Phase review and release

- [x] T-063 — Verify Phase 16 and prepare v0.18.0. [Phase verification](features/022_15a9d26-retire-is-shortcuts/PHASE-REPORT.md)
