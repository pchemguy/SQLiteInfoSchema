# SQLite Info Schema delivery plan

Deliver the read-only reflection surface in [SPEC.md](SPEC.md) through the shared built-in module in [ARCHITECTURE.md](ARCHITECTURE.md) and [DECOMPOSITION.md](DECOMPOSITION.md). [Repository layout](layout.md) gives physical ownership. [TASKS.md](TASKS.md) assigns the work within each milestone.

| Phase | Integrated capability at exit | Prerequisite |
| --- | --- | --- |
| 1. Full catalog reflection | A custom shell and application can read any open schema's complete catalog directly or from stored SQL. | Custom SQLite build inputs |
| 2. Typed catalogs and native inventories | Named instances provide focused catalog listings and live connection and build metadata. | Integrated Phase 1 |
| 3. Statistics and information schema | Clients can use the schema-aware summary and the complete activated companion. | Integrated Phase 2 |

## Phase 1 — Full catalog reflection

The first usable increment reads live catalog rows, native rowids, and stored SQL through the built-in module in the shell and application. Named full catalogs and stored-SQL access complete this first slice. Typed listings, inventories, statistics, and the companion follow once the shared provider works.

| Milestone | Deliverable and exit evidence |
| --- | --- |
| 1.1 Built-in catalog access | Stage and register the read-only module through the custom SQLite dispatcher. Expose the default full catalog. Run the same catalog query in the shell and application against the selected build and compare rows and source rowids with SQLite. Check independent scan state and early close. |
| 1.2 Named and schema-aware full catalogs | Extend the working catalog path to creation defaults and per-query schema selection. Demonstrate omitted, empty, NULL, explicit, and quoted arguments, stored reads at both trust settings, transaction visibility, and denied reads followed by recovery. |
| 1.3 Phase review | After both delivery milestones close, review the combined build, module, and catalog contract. Rerun the representative shell and application flows, check resource and error boundaries, resolve blockers, and record the phase report. |

The 1.2 demonstration lets a maintainer judge whether the instance location and the catalog selected by its argument are clear in actual SQL. Resolve discrepancies in the specification before dependent consumers use the interface.

## Phase 2 — Typed catalogs and native inventories

Reuse the catalog argument and cursor contracts. The typed listings and native inventories are independently useful for inspecting objects and the environment before a summary or companion exists. Their predicates, declarations, and live results also provide the inputs needed by the next phase.

| Milestone | Deliverable and exit evidence |
| --- | --- |
| 2.1 Typed catalog providers | Add named tables, views, indexes, and triggers to the working module. Compare each projection, type filter, order, and default or overridden schema against SQLite. Exercise internal objects, SQLite NULLs, rollback, and denied reads. |
| 2.2 Native inventory providers | Deliver the six native inventory selectors. Compare rows, visible declarations, and compile-option splitting with native results. Two connections show their own attachments and registrations. Compare module registries at equivalent registration states and check authorizer failure and recovery. |
| 2.3 Phase review | After both delivery milestones close, review the shared selector dispatch, read-only and trust behavior, cursor reuse, and the full catalog regression. Resolve blockers and record the phase report for the integrated providers. |

The 2.2 demonstration shows same-schema named sources in use and their live results across connections. Verify that native reads preserve caller authorization and that test-only table-valued PRAGMA adapters do not change the conclusions about the live registry.

## Phase 3 — Statistics and information schema

Statistics require the catalog predicates and native inventory contracts from Phase 2. The companion assembles the complete set of working providers in its own schema. Deliver the summary first so its counts, schema overrides, and errors can be checked independently of activation.

| Milestone | Deliverable and exit evidence |
| --- | --- |
| 3.1 Schema-aware statistics | Deliver all sixteen measurements with the specified keys, value storage classes, and order. Compare different schemas' headers, journal modes and object counts on the same connection. Verify distinct function names, the module count excluding `pragma_*` names, and native read errors. |
| 3.2 Activated information schema | Attach the private companion and create the config table, make all fourteen views work through their local named instances, and expose the schema-aware individual and relation column helpers. Demonstrate manual and startup activation, custom naming, explicit detach/recreation, read-only main, caller savepoint isolation, and failed setup and cleanup. Compare every view under both trust settings. Verify relation metadata and native column metadata in the companion helpers, configuration writes and rollback, table and index system-name filtering, and parity between stats counts and their schema-specific helper rows. |
| 3.3 Consumer and release candidate verification | Compare the combined shell and Python surface, persistent consumers, native probes, and README examples. Exercise both activation configurations and pytest roots. Prepare and independently check the source and checksum for distribution. |
| 3.4 Phase review | After all three delivery milestones close, review cross-provider and lifecycle behavior and the release candidate on the integrated configuration. Rerun applicable regressions, repair blockers, and record the phase and final implementation reports, including any outstanding noncritical findings. |

The 3.2 demonstration shows the complete SQL surface and tests whether users can choose the right direct provider, companion view, or named source for persistent SQL. Verify attachment ownership and failure recovery before the release candidate is accepted.

## Integration, verification and distribution

Every delivery milestone ends with review of the working capability, focused tests and regression checks, blocker repair, and a committed milestone report and handoff. Each phase review evaluates the combined phase separately. After its review milestone closes, integrate and verify the phase on the delivery target before beginning a dependent phase. At demonstrations, the maintainer can continue, amend, simplify, or stop based on the observed results.

Verify the selected custom SQLite library and its source ID as well as the shell. Run the supported build and verification paths with the available GCC or MSVC toolchain. Record unavailable native evidence separately. The complete native probes require the inventory and activation paths and run on the full product. Earlier phases use focused checks whose prerequisites are available at that boundary.

For an authorized release, package the tracked source as `infoschema.c` with `infoschema.c.sha256`. Exercise the filename gate against a deliberately invalid candidate, regenerate from the reviewed source, and pass the actual package name and content checks. After phase integration, tag the exact verified default-branch commit, publish, and read back the release and assets.
