# Feature preparation record

## Identity and request

Campaign `022_15a9d26` starts from `main` at `15a9d26527bd8e1d54c4cc9704e1eba4d0990105` (v0.17.0). The request was “Open a feature campaign. Remove all is__ and any associated code”.

| Role | Branch or source |
| --- | --- |
| Preparation | `design-docs/022_15a9d26-retire-is-shortcuts` |
| Preparation merge target and intended implementation parent | `main` |
| Intended implementation branch | `feature/022_15a9d26-retire-is-shortcuts` |
| Campaign records | [Documentation tasks](FEATURE_DOCS_TASKS.md) and [handoff](../../HANDOFF.md) |
| Main sources | [Project brief](../../PROJECT.md), [architecture](../../ARCHITECTURE.md), [decomposition](../../DECOMPOSITION.md), [specification](../../SPEC.md), [SQL reference queries](../../spec/shortcuts.md), [plan](../../PLAN.md) and [layout](../../layout.md) |

## Scope and decisions

- The requested retirement applies to every built-in `is__*` shortcut and its supporting code. The baseline already exposes the corresponding metadata through companion views and `pragma_schema` instances.
- The baseline C implementation registers the shortcut table, excludes matching module names from the stats count and rewrites the exact activation prefix. The surviving provider shares cursor callbacks with the shortcut module. This distinction determines which code can be deleted.
- Affected consumers include the [project README](../../../../README.md), [contributor instructions](../../../../AGENTS.md), active SQL contracts, [Python tests](../../../../infoschema/tests) and [native C probes](../../../../infoschema/tests/native). Published releases and closed campaign records supply historical context.

## Preparation and tracking

The maintainer approved the brief and selected autodoc, one pass, and implementation through release. Earlier campaigns' approvals apply to their own documents. Tracking is enabled by the project instructions. The nine template tasks were read back with their exact campaign markers and association to [milestone 47](https://github.com/pchemguy/SQLiteInfoSchema/milestone/47) before branch creation. [First task](https://github.com/pchemguy/SQLiteInfoSchema/issues/178) · [Brief review task](https://github.com/pchemguy/SQLiteInfoSchema/issues/179) · [Final package check](https://github.com/pchemguy/SQLiteInfoSchema/issues/186)

| Stage | Evidence |
| --- | --- |
| FDOCS-001 | Verified the released baseline, completed stats migration, available active paths, published preparation branch and tracking identities. The [disclosure](../../../../AI_DISCLOSURE.md) and [manual provenance guidance](../../../ai-logs/AGENTS.md) are already in place. |
| FDOCS-002 | The maintainer approved the published feature brief and selected autodoc and implementation. |
| FDOCS-003 | Reuse the main architecture for activation and named catalog providers. |
| FDOCS-004 | The decomposition locates obsolete registrations and surviving callbacks. |
| FDOCS-005 | The contract covers migration, full registry counts, and literal prefixes. |
| FDOCS-006 | Phase 16 defines a delivery milestone and final review and release milestone. |
| FDOCS-007 | Reuse the C, test, tool and documentation locations from the main layout. |
| FDOCS-008 | T-062 and T-063 have separate verified exits and ordered dependencies. |
| FDOCS-009 | Whole-package QC passed against the approved brief and current baseline. |

The approved package was integrated before Phase 16 tracking was verified and implementation began.
