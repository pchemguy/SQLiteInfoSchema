# Initial delivery plan

Phase 1 delivers live connection inventories and the main catalog. The seven queries share one cursor implementation and one activation lifecycle. The two delivery milestones separate the smallest useful vertical slice from expansion across that shared interface.

| Milestone | Outcome | Exit evidence |
| --- | --- | --- |
| 1.1 Activation and collations | Load the extension, activate a schema and read its first live inventory. | Verify naming, reactivation and the sorted collation rows on SQLite. |
| 1.2 Remaining inventories | Add the six remaining descriptors and their public views. | Compare all seven inventories with the reference queries using the copied application schema. |
| 1.3 Phase review | Verify cumulative behavior, usage and release contents. | Run pytest, compile both entry paths, inspect exported source and checksum. |

Each milestone depends on the one above it. Subsequent campaigns can add related table, column, index and foreign-key queries after this baseline ships.
