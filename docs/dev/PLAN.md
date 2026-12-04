# SQLite Info Schema delivery plan

This is the construction sequence for the design in [SPEC.md](SPEC.md). It starts with the shared built-in module, completes the providers and companion, then qualifies the assembled product. [TASKS.md](TASKS.md) gives the matching work units. [Repository layout](layout.md) locates source, build inputs, tests, and documentation.

## Phase 1. Build integration and catalog module

| Milestone | Work and prerequisites | Exit |
| --- | --- | --- |
| 1.1 Built-in registration and cursor foundation | Stage the extension in the MSVC and GCC harnesses. Connect the generated dispatcher to one `pragma_schema` registration and establish shared declarations, constructor configuration, and cursor callbacks. | A fresh custom connection reads the eponymous catalog. The shell and Python load the selected build. A focused catalog scan demonstrates independent result statements and early close. The full native probes run at 3.1 once all selectors and activation are available. |
| 1.2 Schema-aware catalog providers | Build on 1.1. Complete full and typed catalog definitions, creation and query argument handling, and schema-aware planning and scans. | Compare full and typed results with native catalogs across schema defaults, quoted names, rowids, types, internal objects, transactions, and authorization. |

## Phase 2. Connection metadata and companion

| Milestone | Work and prerequisites | Exit |
| --- | --- | --- |
| 2.1 Native inventories and statistics | Build on 1.2. Add named selectors for native connection and build PRAGMAs. Use those sources and the catalog predicates in schema-aware statistics. | Each inventory matches its native PRAGMA. The ordered sixteen measurements have the documented values and storage classes. Counts reflect the selected schema or calling connection as applicable. |
| 2.2 Companion lifecycle and views | Build on 2.1. Register the three DIRECTONLY activation arities. Compose the complete companion from the providers with same-schema instances and views. | Results match the twelve reference queries. Both startup policies, new and repeated activation, prefix and alias selection, explicit detachment, read-only main, caller transactions, and cleanup paths have observable tests. |

## Phase 3. Integrated verification and distribution

| Milestone | Work and prerequisites | Exit |
| --- | --- | --- |
| 3.1 Cross-interface verification | Build on 2.2. Exercise shell and Python consumers, stored and direct SQL, the native C probes, and both trust settings. Validate the build instructions and test entry points. | The supported suite passes for the declared platform/configuration matrix. Record the loaded library, SQLite source ID, results and any native verification outside the run. |
| 3.2 Release packaging and publication | Build on 3.1. Version the reviewed tree and prepare the tracked source and checksum. | Validate exact asset names and bytes. Integrate the verified result, tag its default-branch commit, publish, and read back the release and assets. |

At each milestone compare against the matching specification and test owners. The shared catalog tests qualify the scan contract before activation adds companion SQL. The cross-interface checks qualify the combined paths after activation is in place. Keep release evidence with the applicable delivery record.
