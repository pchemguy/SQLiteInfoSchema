# Delivery plan

Phase 1 delivers live connection inventories and the main catalog. The seven queries share one cursor implementation and one activation lifecycle. The two delivery milestones separate the smallest useful vertical slice from expansion across that shared interface.

| Milestone | Outcome | Exit evidence |
| --- | --- | --- |
| 1.1 Activation and collations | Load the extension, activate a schema and read its first live inventory. | Verify naming, reactivation and the sorted collation rows on SQLite. |
| 1.2 Remaining inventories | Add the six remaining descriptors and their public views. | Compare all seven inventories with the reference queries using the copied application schema. |
| 1.3 Phase review | Verify cumulative behavior, usage and release contents. | Run pytest, compile both entry paths, inspect exported source and checksum. |

Each milestone depends on the one above it.

Phase 2 delivers the other eleven canonical inventories. Milestone 2.1 implements them together and checks every helper and view against the reference SQL. Milestone 2.2 verifies both build modes and desktop clients, incorporates the view reference and prepares the 0.2.0 release.

Phase 3 adds the optional native environment inventory. Milestone 3.1 implements the guarded module, public view and isolated SQL tests. Milestone 3.2 checks both entry paths, build states, desktop clients and release inputs. [Phase review](features/009_3f2b71b-environ/PHASE-REPORT.md)

Phase 4 adds the optional SQLite binary path. Milestone 4.1 checks engine identity, registration and stats. Milestone 4.2 verifies both entry points, desktop clients and release inputs. [Phase review](features/011_a05e84f-sqlite-path/PHASE-REPORT.md)
