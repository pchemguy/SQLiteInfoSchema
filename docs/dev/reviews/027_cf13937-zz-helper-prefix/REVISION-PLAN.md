# Revision plan for the `zz__` helper prefix

## Campaign and decisions

- Campaign `027_cf13937` branches from `main` at `cf13937227f86198645217d30a61ede44383dd30`.
- Working branch `revision/027_cf13937-zz-helper-prefix` targets `main`.
- The maintainer requested replacing the leading `_` on the automatically created companion helpers with `zz__`. This applies to all twelve backing tables and the view definitions that read them.
- Public view names, caller-selected aliases and view prefixes, the registered `pragma_schema` module, and source selectors keep their existing contract. Direct consumers of the renamed helpers use the new names.
- State is planned, pending authorization to implement. Implementation evidence will go in `REVISION-REPORT.md`.

## Authoritative project updates

| Document | Planned change | Required before |
| --- | --- | --- |
| [Specification](../../SPEC.md) | Document the twelve fixed `zz__` backing names, their public view mappings, and their independence from the custom view prefix. | V-002 |
| [README](../../../../README.md) | Update the mapping, direct helper examples, and description of custom activation with the source change. | V-003 |

## Ordered revisions

| Action | Outcome and targets | Dependencies | Recheck and regressions |
| --- | --- | --- | --- |
| V-001 | Update the specification for the rename. | Authorized plan. | Check the twelve mappings against the intended companion schema. |
| V-002 | Update the backing-table DDL and every corresponding view source in [infoschema.c](../../../../src/infoschema.c), including the `main_schema` definition used for attachment ownership. Update the README and every [test and native fixture](../../../../infoschema/tests/) that uses or asserts a helper name in the same change. | V-001. | Verify all twelve new names, the absence of the old helper set, direct schema overrides, repeated activation, detach and recreate, and cleanup when a custom view name collides with a helper. |
| V-003 | Verify the revised candidate and record the results. | V-002. | Rebuild the custom runtime. Compare default and custom companion views with native references under both `trusted_schema` values. Run the full pytest suite, including read-only and fault injection checks, shell parity, and README examples. |

## Execution and persistence

Publish and verify each completed action with its observed checks in the revision report. After the complete revised candidate passes verification, integrate the authorized result into `main` and verify the published target. Keep the campaign evidence on its revision branch.

## Limits and stopping

This opening publishes the plan and handoff. Implementation begins at the next authorized checkpoint. Scope covers the automatically created companion and its consumers in the current source, tests, and documentation.
