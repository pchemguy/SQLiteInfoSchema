# Feature 029 specification review

## Current gate

Ready for review. The [specification](FEATURE-SPEC.md) at blob `a25b11dc6c250ce753d02d54d7c6d197b2b36f5d` conforms to the [accepted feature brief](FEATURE.md), blob `2ab76b0af75c9009f4e08395e84bbdc515cb4697`, and the [component design](FEATURE_DECOMPOSITION.md), blob `d85e3f3f27bd6ff9658c85287f9c8bd44559efcd`, accepted at `c40f604f9c1991db4795158dca7187026f09454c`. The [main specification](../../SPEC.md) at the campaign baseline supplies the retained activation, schema, provider, and result contracts.

## Coverage

| Area | Assessment |
| --- | --- |
| Activation and state | The three-argument signature, accepted integer values, default, live update, ownership, and error preservation have observable checks. Existing attachment naming and savepoint behavior are retained. |
| Schema resolution | All six schema-aware public views use `main`. Direct helper calls retain explicit schema selection, and inventories remain connection-wide. The acceptance comparisons distinguish `main` from an attached schema rather than comparing empty or identical catalogs. |
| Catalog and stats composition | The same effective schema reaches all four helper counts and the schema-specific header and journal measurements. Visibility applies to table and index rows once, in the helpers that the stats query counts. The contract preserves output keys, order, and types. |
| Compatibility | Independent providers, trust settings, authorization, read-only behavior, and attachment failure handling stay within the existing boundaries. The spec identifies the changed default for companion tables and indexes. |

Compared the scope and contracts with their design and main-spec owners, and checked local links, SQL examples, schema defaults and overrides, and the required `UNION ALL` composition. The document review found no open blockers in this scope. Acceptance scenarios describe future implementation checks.
