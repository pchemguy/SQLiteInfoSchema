# Revision plan for the `~` helper prefix

## Campaign and decisions

- Campaign `028_bde2cc4` branches from `main` at `bde2cc4aeeced2ecab23cf7c3f4da655f85f3b84`.
- Working branch `revision/028_bde2cc4-tilde-helper-prefix` targets `main`.
- Replace the fixed `zz__` prefix on all twelve companion backing tables with `~`. Quote the helper identifier in every SQL reference, as in `information_schema."~tables"('aux')`.
- The existing `isa()` prefix grammar keeps public view names distinct from `~` helper names. The backing tables remain listed in the companion schema, and all twelve continue to use the one registered `pragma_schema` module.
- A Linux GCC smoke check on the baseline created `"~tables"` manually. With `trusted_schema=OFF`, both a stored view using the helper and a direct call with an attached-schema argument returned the expected rows.
- State is planned, pending implementation authorization. Verification evidence will go in `REVISION-REPORT.md`.

## Authoritative project updates

| Document | Planned change | Required before |
| --- | --- | --- |
| [Specification](../../SPEC.md) | Record the twelve fixed names, SQL identifier quoting, and the separation between helper names and valid custom view names. | V-002 |
| [README](../../../../README.md) | Update the mapping, direct helper examples, and custom activation explanation with the source change. | V-003 |

## Ordered revisions

| Action | Outcome and targets | Dependencies | Recheck and regressions |
| --- | --- | --- | --- |
| V-001 | Update the specification for the new prefix and quoting rule. | Authorized plan. | Check all twelve mappings against the intended companion schema. |
| V-002 | Rename the generated backing tables in [infoschema.c](../../../../src/infoschema.c). Use double-quoted SQL identifiers in the table creation statements and all view sources, including the ownership-marked `main_schema` definition. Update the README and existing [tests](../../../../infoschema/tests/) that generate, query, inspect, or deny creation of helpers. | V-001. | Check the exact `~` helper set, absence of the old helper set, and unchanged module registration. Replace the former `zz__` collision test with successful activation using that public view prefix and verify the corresponding views and helpers. |
| V-003 | Rebuild and verify the revised candidate. | V-002. | Exercise default and custom companions with both `trusted_schema` settings, quoted direct and stored helper calls with schema overrides, repeated activation, detach and recreate, authorizer failures, and the full pytest suite including shell and README examples. |

## Execution and persistence

Publish each verified action with its evidence in the revision report. After verifying the completed candidate, integrate it into `main` and verify the published target.

## Limits and stopping

The opening publishes the plan and handoff. Implementation begins at the next authorized checkpoint. Scope covers the companion helper names, their SQL references, and the corresponding tests and current documentation.
