# Review of the Phase 6 plan

## Current gate

**Delivery strategy and layout ready for task derivation.** The [phase plan and layout](FEATURE-PLAN.md), blob `f7fb02230019aba8b0d467d8d51e74a479038fdb`, cover the [feature specification](FEATURE-SPEC.md), blob `087b2fc0bbf0dadc25d99f9e52e777c7a677db8e`. The [specification review](FEATURE-SPEC-REVIEW-REPORT.md) records its contract checks.

## Initial strategy review

The [main plan](../../PLAN.md) (blob `4cda7401210140a528c4ecbb75446c191ac53f8f`) ends with the integrated Phase 5. The accepted [brief](FEATURE.md) identifies every public name and a single breaking release. Compared the proposed milestone exits with every acceptance group in the specification.

| Phase 6 coverage | Assessment |
| --- | --- |
| One delivery milestone, 6.1 | One shared name field and one public map are the change. The milestone brings the source, paired reference headings, running consumers and migration examples into agreement. Splitting producers from consumers across releases would leave existing project examples or part of the promised name map unusable. |
| One final review milestone, 6.2 | A dedicated review follows closure of 6.1. It covers the custom Python library and shell, both pytest entry points, supported platforms, release inputs and publication from the integrated source. This milestone is excluded from the delivery count. |
| Boundary coverage | Fresh handles and native parity cover registration and row semantics. Reopened stored SQL, both trust settings, application objects and caller-attached views cover actual consumers. The phase demonstrates a working upgrade before release. |
| Earlier work | The prior phase owns the shared innocuous constructor. The rename reuses it and retains the SQL backing queries. The application owns changes to stored definitions. The project’s consumers and live documentation are part of the rename. |

Strategy review found no missing outcome or open behavioral decision. Layout coverage is the next review.

## Revision 1 — Review of the repository layout

The strategy accepted at [commit 476e774](https://github.com/pchemguy/SQLiteInfoSchema/commit/476e774da3bede969aac75d7a2ffce68eb9fafc9) had plan blob `14c9852aa30d0c7f184dc916307d8d3a222514b8`. The current plan adds the file allocation for Phase 6. Compared it with the [main layout](../../layout.md), blob `57b223a121cf20c86d08c932ba834fb29875844b`, and the v0.5.0 source and test tree.

- Traced each public name from `infoschemaDefs` through the reference heading to the pytest lookup keys. The function comparator, module registry assertions, statistics shadow fixtures and stored-SQL parameter lists all consume those names. The native `probe_funcs` fixture registers its own module.
- Located consumers outside production C, including the fixture’s session-start probe, the root README examples executed by pytest and the contributor’s fresh-connection command. Both pytest configurations select the same tests. The build recipe selects the custom library.
- Verified that the layout names existing owners for current contracts, release metadata and delivery evidence. Checked all relative paths and fragments in the feature documents. The reserved report filenames refer to future outputs.

The allocation adds no implementation milestone and preserves the initial acceptance and release criteria. The review found no outstanding layout or strategy issue.
