# SQLite Info Schema implementation tasks

The current shell query is `SELECT * FROM is_funcs`. The completed tasks below retain the SQL names used when their checks ran. T-003 supplies the build and demonstration recipe. The [delivery plan](PLAN.md) defines the phase exits. The [layout](layout.md) assigns source and test locations, the [decomposition](DECOMPOSITION.md) defines the C ownership rules, and the [specification](SPEC.md) and [reference SQL](spec/shortcuts.md) define acceptance.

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
