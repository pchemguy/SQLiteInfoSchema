# Revision plan for the hidden schema column

## Campaign and scope

- Campaign `033_49a759c` starts from `main` at `49a759c15add643819d8fdfee7a41e638fb117b2`.
- Working branch `revision/033_49a759c-schema-column` targets `main`.
- The maintainer requested the name `schema` throughout the extension. Use `schema TEXT HIDDEN` in the full catalog, typed catalogs, and stats. Reflect the name in current documentation, examples, and tests.
- Treat `schema` as the replacement name in explicit projections and equality predicates. Document the edit for stored SQL that names the former column.

## Ordered revisions

| Action | Outcome and targets | Verification |
| --- | --- | --- |
| V-001 | Rename the declarations in [the C source](../../../../src/infoschema.c) and update tests and current project documentation. | Check the declared name and hidden flag on each schema-aware source, explicit projection, equality-based selection, and positional selection. |
| V-002 | Verify the complete change and record the results. | Run the full suite in both Linux startup configurations. Compare the baseline and revised behavior of a stored query that names the hidden column and verify the updated query. |

## Execution and stopping point

The maintainer authorized execution. Publish the plan and revision evidence, then integrate the verified change into `main`.
