# Revision plan for direct catalog calls in stored views

Campaign `015_7c3e7f0` starts at `7c3e7f027b167e77e0e4fca08f0669cfea53a3be`. The creation parent and integration target are `main`. The working branch is `revision/015_7c3e7f0-pragma-schema-stored-views`.

The user requested automated coverage for the existing behavior described by the [catalog contract](../../SPEC.md#catalog-queries-and-named-instances). Existing tests cover named instances in views and direct catalog queries. The missing case is a stored view with a direct `pragma_schema` reference in its `FROM` clause.

| Action | Change | Acceptance |
| --- | --- | --- |
| V-001 | Add pytest coverage for a view in `main` and a view in an attached `information_schema`, using each requested form directly: `pragma_schema`, `pragma_schema('')`, `pragma_schema(NULL)`, and `pragma_schema('main')`. | With `trusted_schema` set to both `OFF` and `ON`, both views return the ordered rows from the native main catalog. Create the attachment without InfoSchema activation so the test exercises the direct call independently of the companion's named instance. Run the full suite on both Linux activation build variants. |

This is a test-only revision of released behavior. There is no new delivery phase to activate.
