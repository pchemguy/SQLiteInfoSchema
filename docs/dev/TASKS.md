# SQLite Info Schema implementation tasks

These work items describe how to construct and verify the current design. The `BUILD` identifiers are local to this checklist. Use the same phases and milestones as [PLAN.md](PLAN.md) and resolve repository paths with [layout.md](layout.md).

## Phase 1. Build integration and catalog module

### 1.1 Built-in registration and cursor foundation

| Task | Depends on | Work and completion check |
| --- | --- | --- |
| BUILD-01 | None | Configure the MSVC and GCC hooks to stage [infoschema.c](../../src/infoschema.c) with `SQLITE_ENABLE_INFOSCHEMA`. Confirm that the generated dispatcher calls `sqlite3InfoschemaInit` and that the custom shell and loaded Python library identify the selected SQLite build. [Build layout](layout.md#build-inputs-and-outputs) · [Library selection](../../infoschema/tests/conftest.py) |
| BUILD-02 | BUILD-01 | Implement the single module registration, read-only innocuous constructor, and shared scan callbacks. Exercise the eponymous full catalog as the first working scan. Check independent catalog scans and early close here. Run the existing native restart and failure probes in BUILD-08 after their inventory and activation dependencies exist. [Callback contract](DECOMPOSITION.md#virtual-table-callbacks) |

### 1.2 Schema-aware catalog providers

| Task | Depends on | Work and completion check |
| --- | --- | --- |
| BUILD-03 | BUILD-02 | Implement full and typed catalog definitions. Parse named creation defaults and handle one hidden schema argument. Quote the effective schema, retain the native rowid and SQL NULLs, and apply the documented type predicates. Verify empty, main, attached and quoted schemas, malformed inputs, transaction state, and authorization. [Catalog contract](SPEC.md#providers-and-result-behavior) · [Catalog tests](../../infoschema/tests/test_catalog.py) |

## Phase 2. Connection metadata and companion

### 2.1 Native inventories and statistics

| Task | Depends on | Work and completion check |
| --- | --- | --- |
| BUILD-04 | BUILD-03 | Add `module_list`, `collation_list`, `compile_options`, `function_list`, `pragma_list`, and `database_list` to the shared module. Preserve native rows and visible declarations. Split compile options and check live registrations, authorization, and zero query arguments. Use named-provider cases at this milestone and run the companion-dependent inventory and function cases after BUILD-07. [Inventory tests](../../infoschema/tests/test_inventories.py) · [Function tests](../../infoschema/tests/test_funcs.py) |
| BUILD-05 | BUILD-04 | Add the `stats` selector. Bind schema-specific headers and journal mode, count catalog items with the typed filters, and combine identity and native inventory measurements. Verify all keys in order, SQLite value types, full module count, distinct function names, schema override, and error recovery. [Statistics reference](spec/shortcuts.md#stats) · [Statistics tests](../../infoschema/tests/test_stats.py) |

### 2.2 Companion lifecycle and views

| Task | Depends on | Work and completion check |
| --- | --- | --- |
| BUILD-06 | BUILD-05 | Implement alias and prefix validation, ownership detection, private attach, and one-time schema creation. Install the twelve local backing instances and matching views with the contract's columns and ordering. Exercise repeated activation, attachment conflicts, external detachment, alternate prefixes, and both trust settings. [View mapping](SPEC.md#companion-views) · [Activation tests](../../infoschema/tests/test_activation.py) |
| BUILD-07 | BUILD-06 | Add `isa` arities and default startup activation through the shared routine. Check DIRECTONLY behavior, environment and compile-time opt-outs, read-only main, caller transaction and savepoint isolation, and failed setup or cleanup. [Activation contract](SPEC.md#activation) · [Lifecycle tests](../../infoschema/tests/test_activation.py) |

## Phase 3. Integrated verification and distribution

### 3.1 Cross-interface verification

| Task | Depends on | Work and completion check |
| --- | --- | --- |
| BUILD-08 | BUILD-07 | Run complete shell and library comparisons, connection-local tests, stored view and firing trigger checks after reopen, and write-rejection and authorizer checks. Run the native cursor, fault, and read-only probes and validate README examples. Run pytest from both supported roots against the selected activation builds and record native platform limits. [Surface tests](../../infoschema/tests/test_surface.py) · [Native checks](../../infoschema/tests/test_cursor.py) · [Test guide](../../tool/README.md#run-pytest-with-the-custom-library) |

### 3.2 Release packaging and publication

| Task | Depends on | Work and completion check |
| --- | --- | --- |
| BUILD-09 | BUILD-08 | Prepare VERSION, release notes, and the tracked source and SHA-256 files. Execute the artifact-name and checksum checks. Integrate the verified tree, tag the exact default-branch commit, publish the release, and verify its hosted source and checksum. [Versioning guidance](../../AGENTS.md#versioning-and-releases) |
