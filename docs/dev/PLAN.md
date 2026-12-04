# SQLite Info Schema delivery plan

The current function listing is `SELECT * FROM information_schema.functions;` after companion activation. Phases 1 through 5 below use the SQL names shipped in those releases. Phases 2 through 4 add connection and build inventories, main-schema listings, and a sixteen-row summary. Each increment runs through the same built-in dispatcher. The [specification](SPEC.md) and [reference SQL](spec/shortcuts.md) define what each companion view must return.

| Phase | New shortcuts | What the user can inspect at phase exit |
| --- | --- | --- |
| 1. Function discovery | `funcs` | Which functions and overloads the shell or application can call on its own connection. |
| 2. Connection and build inventories | `databases`, `colls`, `mods`, `pragmas`, `comps` | Which databases are open, which facilities the connection exposes, and which options SQLite was built with. |
| 3. Main-schema objects | `tables`, `views`, `indexes`, `triggers` | What is defined in the main database, including creation SQL and SQLite-created indexes. |
| 4. Database statistics | `stats` | Sixteen ordered version, settings, and count measurements alongside all ten detail listings. |
| 5. Stored-schema reflection | Existing public tables | Persistent views and firing triggers and caller-created companion views can read each public table at either trust setting. |
| 6. Prefixed SQL names | All public names use `is_` | One public map serves direct, stored and attached SQL consumers. Applications migrate their stored definitions. |
| 7. Main schema catalog | `main_sqlite_schema` | A single read returns the main catalog’s source rowids, object names and definitions. |
| 8. Information schema activation | `isa` and `information_schema.main_schema` | A connection can activate, configure and reset its in-memory companion schema. |
| 9. Information schema inventories | Six companion views and eleven `is__` names | Read live inventories in the attached schema with either trust setting. |
| 10. Catalog backing for the information schema | Named `pragma_schema` catalog | Read any attached schema catalog through a named instance and use the same path for the companion's main view. |
| 11. Module inventory backing | Complete native registry through `_modules` | Use the existing module to back the companion inventory under either trust setting. |
| 12. Native inventory backing | Four local native inventory instances | Use native PRAGMAs for collations, compile options, functions and supported PRAGMAs under either trust setting. |

## Phase 1. Function discovery

`funcs` exercises the complete route from connection initialization through a virtual table cursor to a SQL result. It gives the user the motivating shortcut and establishes the shared module that every later name uses. Register each shortcut as its working definition is delivered. The other ten names first appear in their respective phases.

| Milestone | Deliverable and exit evidence |
| --- | --- |
| 1.1 Built-in function listing | Integrate the local source into the custom amalgamation with `SQLITE_ENABLE_INFOSCHEMA` and the generated `sqlite3ExtraAutoExtInit` dispatcher. The existing `sqlite3InfoschemaInit(db)` delegates to `infoschemaInit(db)`, which performs every SQL object registration. On a fresh custom shell connection, the short query returns the same six columns, rows, and sort keys as the native function list. Supply the build invocation and both queries so the maintainer can try the shortcut. |
| 1.2 Function discovery in applications | Exercise the same module from an application using the custom SQLite library. Register two arities of one function on one of two connections and find both only there. Check native column declarations, multiplicity, ties, numeric versus text filters, an explicit outer sort, and independent scans. Exercise rejected arguments, writes, explicit virtual table creation, and precedence of a stored object named `funcs`. On cursor restart, verify the previous statement is finalized and row numbering restarts at one. Controlled registration, allocation, prepare, and step failures must preserve their SQLite result codes through cleanup, including `SQLITE_NOMEM` for an allocation failure. |
| 1.3 Phase review | Verify the shell and application examples against the integrated build. A new connection can inspect its own functions without setup SQL or changes to either catalog. Closing one scan early leaves another usable, and finalizing the caller's statements permits a normal connection close. |

The 1.1 demonstration lets the maintainer judge whether the short name, columns, and ordering suit an actual shell session. A problem with the dispatcher or SQL interface can be corrected before adding names. The [architecture](ARCHITECTURE.md) owns the build path, and the [component decomposition](DECOMPOSITION.md) owns the immutable definitions, connected tables, per-cursor statements, and C interfaces.

## Phase 2. Connection and build inventories

Build on the working registration and cursor path. These five shortcuts describe the environment in which a statement runs. They can be used on an empty main database. Object definitions and summary counts have separate exits in Phases 3 and 4.

| Milestone | Deliverable and exit evidence |
| --- | --- |
| 2.1 Open databases | `databases` matches the native database list in its native order, with the same column declarations. Create a temporary table, then attach and detach a database on one connection. A fresh scan follows each change, while a second connection retains its own list. |
| 2.2 Collations, modules, and PRAGMAs | `colls`, `mods`, and `pragmas` match their native columns, values, multiplicities, and scan orders. A connection-local collation distinguishes two handles. For `mods`, prepare the relevant PRAGMA references before comparing inventories so both scans observe the same registered modules. With five shortcut names now available, inject a registration failure between the first and last calls. The dispatcher must receive the original code and subsequent calls must be skipped. |
| 2.3 Compile options | `comps` matches the running build's option list. Verify bare flags, empty values, quoted text, and additional equals signs against the same splitting expression, using controlled input for cases absent from the build. The public columns have no declared type, and names and values have text storage. |
| 2.4 Phase review | All six delivered shortcuts work together in the integrated build. Compare each with its native query on the same connection, including after attachment and local registration changes. Repeat Phase 1's shell and application checks. |

## Phase 3. Main-schema objects

The next increment answers which objects belong to `main` even when `temp` or an attached database contains identically named objects. It uses the shared module from Phase 1. Phase 2 precedes it so the database-list shortcut is available when demonstrating why an attached database is visible while its objects are absent from the main catalog listings.

| Milestone | Deliverable and exit evidence |
| --- | --- |
| 3.1 Tables and views | `tables` and `views` return the stored names and DDL with TEXT declarations and name ordering. A user table named `sqliteXdemo` is visible and the internal `sqlite_sequence` table is excluded. Verify an empty listing, uncommitted DDL and rollback, and one-based row IDs through filtering, a self-join, and interleaved scans of `tables`. |
| 3.2 Indexes and triggers | `indexes` and `triggers` return main-schema rows in their specified orders. Check an explicit index and a catalogued automatic index with SQL NULL, an actual trigger definition, and same-named objects in other schemas. A denied backing catalog read surfaces as an error and a new scan succeeds when access is restored. |
| 3.3 Phase review | Run all ten detail listings. The specification fixture yields two tables, one view, two indexes, and one trigger in the four main listings. Compare ordered rows, declarations, and SQL values with the native queries. Recheck connection inventories with the same attachments present. |

The main/attached example gives the maintainer a concrete way to assess whether the documented schema scope is clear. Reuse the four listing predicates in Phase 4 so a later change to table selection cannot silently change only one count.

## Phase 4. Database statistics

`stats` depends on the verified catalog predicates and inventory semantics. It reads their native sources directly on the caller's connection, so an ordinary table shadowing a shortcut cannot redirect a measurement. Deliver all sixteen keys together so consumers can rely on the specified shape on first use.

| Milestone | Deliverable and exit evidence |
| --- | --- |
| 4.1 Connection statistics | Expose only `name` and `value`, both untyped. Compare all sixteen keys and their values in the reference order, including three text and thirteen integer values. Give main and an attached database distinct header values and journal modes. Check an empty main schema, then reconcile the populated fixture's four counts with its listings. Two arities add one distinct function name. Compare the module count at a fixed registration state. |
| 4.2 Phase review | Run the full specification on two fresh connections to the integrated build. Verify all eleven names and their read-only behavior, reference rows and SQLite types, transaction visibility, independent cursors, and recovery after errors. Verify the user documentation's shell and application examples. Record the final result and aggregate any outstanding non-critical findings with their follow-up owners. |

## Phase 5. Stored-schema reflection

| Milestone | Deliverable and exit evidence |
| --- | --- |
| 5.1 Stored-schema access | Configure the shared constructor. Compare all eleven public tables with persistent views, executed triggers and in-memory companion views over reopened connections. The native fault probe verifies failure cleanup and retry. |
| 5.2 Phase review | Review the combined custom build, incorporate accepted contracts, archive the feature preparation records and publish v0.5.0 after verified integration. |

The extension consumes the caller's existing connection. The tests own the in-memory attachment and its companion views. The [campaign records](features/001_335f2a9-innocuous-vtables/README.md) link the verification evidence.

## Phase 6. Prefixed SQL names

| Milestone | Deliverable and exit evidence |
| --- | --- |
| 6.1 SQL rename and migration | Register the eleven prefixed names and update SQL consumers and reference headings. Compare direct and stored results with their native sources, demonstrate old-name retirement and normal object precedence, and migrate a working stored view and firing trigger across a reopen. |
| 6.2 Phase review | Verify custom Linux GCC and native Windows MSVC builds, both pytest roots, the missing-README layout and the release source and checksum. Integrate the result and publish v0.6.0 with the breaking migration map. |

The [campaign record](features/002_c0633ee-is-vtable-prefix/README.md) contains the reviewed design and verification. The [upgrade guide](../../README.md#upgrading-from-v050) describes the user-facing change.

## Phase 7. Main schema catalog

| Milestone | Deliverable and exit evidence |
| --- | --- |
| 7.1 Main catalog access | Register `main_sqlite_schema` first and expose the native five-column projection. Compare complete ordered results, visible catalog rowids, main-only scope, transaction visibility, authorized reads and stored consumers. Observe registration order and controlled failures in the native test. |
| 7.2 Phase review | Verify the custom Linux GCC and native Windows MSVC builds, both pytest roots, the missing-README layout, and release source and checksum. Publish v0.7.0 from the verified integration. |

The [campaign record](features/003_47cded7-main-sqlite-schema/README.md) contains the accepted design and verification.

## Phase 8. Information schema activation

| Milestone | Deliverable and exit evidence |
| --- | --- |
| 8.1 Activate and configure the information schema | Verify explicit activation, owned-attachment replacement and reset, original SQLite errors, default startup, and both opt-outs. Compare the view to the main catalog on the same connection. |
| 8.2 Phase review | Verify custom Linux GCC and native Windows MSVC, both build variants, pytest roots, the missing-README layout, and release source and checksum. Publish v0.8.0 from the verified integration. |

The [campaign record](features/004_3359bce-information-schema-activation/README.md) contains the reviewed design and verification.

## Phase 9. Information schema inventories

| Milestone | Deliverable and exit evidence |
| --- | --- |
| 9.1 Inventory views and matching virtual tables | Verify all eleven name replacements, the six live views, prefix normalization, both trust settings, and attachment recovery. |
| 9.2 Phase review | Verify custom SQLite, both pytest roots, build opt-outs, and the v0.9.0 release source and checksum. |

The [campaign record](features/007_898313b-inventory-views/README.md) contains the SQL contract, migration and verification.

## Phase 10. Catalog backing for the information schema

| Milestone | Deliverable and exit evidence |
| --- | --- |
| 10.1 Named catalog and companion activation | Verify named catalog instances, source selection, trust settings, cursor independence, and live catalog results. Install `_catalog` before the companion views while preserving the activation and cleanup contract. |
| 10.2 Phase review and release | Verify the custom GCC and MSVC builds, both startup policies and pytest roots, and the release source and checksum. |

## Phase 11. Module inventory backing

| Milestone | Deliverable and exit evidence |
| --- | --- |
| 11.1 Module inventory instance | Verify the separate declaration, complete native registry without additional registrations, and companion activation and trust behavior. |
| 11.2 Phase review and release | Verify the two custom Linux build variants, archived evidence and the v0.13.0 source and checksum. |

[Feature evidence](features/016_3d8d587-module-inventory-instance/README.md)

## Phase 12. Native inventory backing

| Milestone | Deliverable and exit evidence |
| --- | --- |
| 12.1 Inventory instances and views | Verify the four native layouts and companion views, preserving output and registry membership. |
| 12.2 Phase review and release | Verify both Linux startup configurations, the archive and the v0.14.0 source and checksum. |

[Feature evidence](features/017_af16490-inventory-view-backing/README.md)

## Phase 13. Database inventory backing

| Milestone | Deliverable and exit evidence |
| --- | --- |
| 13.1 Database instance and view | Verify native database rows, connection scope, ordering, authorization and both trust settings. |
| 13.2 Phase review and release | Verify both Linux startup configurations, the feature archive and the v0.15.0 source and checksum. |

[Feature evidence](features/019_0d98ea3-database-inventory-backing/README.md)

## Phase 14. Typed catalog backing

| Milestone | Deliverable and exit evidence |
| --- | --- |
| 14.1 Typed catalog instances and views | Verify projections, filters, ordering, schema inputs and defaults, authorized reads, and writable connection rollback. |
| 14.2 Phase review and release | Verify both Linux startup configurations, the feature archive, and the v0.16.0 source and checksum. |

[Feature evidence](features/020_816a74c-typed-catalog-backing/README.md)

## Phase 15. Stats backing

| Milestone | Deliverable and exit evidence |
| --- | --- |
| 15.1 Stats instance and view | Verify native measurements, schema inputs, transaction visibility, view compatibility, and recovery. |
| 15.2 Phase review and release | Verify both Linux startup configurations, the feature archive, and the v0.17.0 source and checksum. |

[Feature evidence](features/021_29df7be-stats-backing/README.md)

## Phase 16. Shortcut retirement

| Milestone | Outcome | Verification |
| --- | --- | --- |
| 16.1. Companion-only implementation | Retire the twelve legacy registrations and migrate callers to the companion and named providers. | Verify the full module count, literal prefixes, and the surviving interfaces. |
| 16.2. Phase review and release | Deliver v0.18.0 and archive the campaign evidence. | Run both Linux startup configurations and validate the source and checksum. |

[Feature evidence](features/022_15a9d26-retire-is-shortcuts/README.md)

## Integration and review

- Before implementing an eligible phase, read back its GitHub phase label, milestones, and task issues. Every task issue must carry its phase label and belong to its own milestone. An unverified association blocks implementation of the affected phase.
- Use the repository's MSVC harness and extension-hook convention for the target build. Check the staged source, feature define, and generated dispatcher call together. Exercise a real custom shell and library, recording the SQLite source ID and verifying provider and companion availability in each. Use pytest against that library. When MSVC is unavailable on the verification host, run the same built-in integration with the available compiler and record the native Windows run as outstanding.
- At every increment, compare results on the same handle with the applicable reference queries, preserving row multiplicity and allowing ties on the specified sort keys. Check visible columns, declared types, and stored values separately. Add usage examples as reflection interfaces become available. Keep any refinements to the internal model in the decomposition and any proposed SQL or error-contract changes in the specification. Resolve a change there before a dependent consumer relies on it.
- Each delivery milestone ends with code review of the whole increment, focused checks and regressions, repair of blockers, a committed report, and an updated handoff. Give that review a separate task only when the milestone has at least four delivery tasks and its phase has at least two delivery milestones. Otherwise the final delivery task carries it.
- Each phase's last milestone has one review task. It starts after all delivery milestones have closed. Review interactions across milestones, fix blockers, publish the evidence, and verify the integrated result before starting an authorized next phase. At the shell and schema demonstrations, the maintainer can use the observed results to continue, amend, simplify, or stop the planned work.
