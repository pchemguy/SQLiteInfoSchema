# Revision plan for the Info Schema helper name

## Campaign and scope

- Campaign `032_e42e1bf` starts from `main` at `e42e1bfca23e4ef76d58ab17cceb7d739ca8d3ac`.
- Working branch `revision/032_e42e1bf-infoschema-helper` targets `main`.
- The maintainer selected `infoschema_helper` and requested the rename. The registered module, eponymous query source, and generated `USING` clauses use the new name.
- Treat the rename as a replacement of the old SQL name. Document the upgrade procedure for saved queries and databases that contain persistent virtual tables declared with `USING pragma_schema`.

## Ordered revisions

| Action | Outcome and targets | Verification |
| --- | --- | --- |
| V-001 | Rename the SQL module in [the C source](../../../../src/infoschema.c), tests, and user and project documentation. Update SQL-facing diagnostic names. Keep argument forms, selectors, results, and activation semantics compatible with the new name. | Check the registration, generated SQL, native and Python callers, stored views and triggers under both trust settings, and rejection of the old name. |
| V-002 | Verify the complete change and record the results. | Run the Linux suite with startup activation enabled and compiled out. Exercise the documented persistent-table migration between the baseline and candidate, and preserve exact historical references in past revisions and releases. |

## Execution and stopping point

The maintainer authorized execution. Publish the plan, scoped changes and verification evidence, then integrate the completed revision into `main`.
