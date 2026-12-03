# Feature preparation record

## Identity and request

- Campaign `021_29df7be` starts at `29df7be15d66191503b6b9ce844cec645cd64db1` on `main`.
- Preparation branch `design-docs/021_29df7be-stats-backing` targets `main`. Implementation will use `feature/021_29df7be-stats-backing` based on the published preparation result.
- The maintainer requested migration of the companion `stats` view to local backing, continuing the companion-view migrations. The maintainer then required a schema argument on `_stats`.
- Governing sources include [SPEC](../../SPEC.md), [ARCHITECTURE](../../ARCHITECTURE.md), and the [prior migration](../020_816a74c-typed-catalog-backing/README.md).

## Current control

- Autodoc, one pass, with the default strict scope. The maintainer approved the brief and directed implementation, including package QC and Phase 15.
- [Preparation milestone #44](https://github.com/pchemguy/SQLiteInfoSchema/milestone/44) and all nine issue associations were verified before repository changes.

| Stage | Issue | Evidence |
| --- | --- | --- |
| FDOCS-001 | [#167](https://github.com/pchemguy/SQLiteInfoSchema/issues/167) | Baseline, scope, branch identities, provenance and tracking verified. |
| FDOCS-002 | [#170](https://github.com/pchemguy/SQLiteInfoSchema/issues/170) | The maintainer approved the published brief and selected autodoc and implementation. |
| FDOCS-003 | [#169](https://github.com/pchemguy/SQLiteInfoSchema/issues/169) | Reuse the main architecture for per-connection scans and companion activation. |
| FDOCS-004 | [#166](https://github.com/pchemguy/SQLiteInfoSchema/issues/166) | The decomposition assigns schema input, measurement collection, and cursor cleanup to the existing module. |
| FDOCS-005 | [#168](https://github.com/pchemguy/SQLiteInfoSchema/issues/168) | The contract fixes the schema-dependent measurements, native inventory semantics, trust, and errors. |
| FDOCS-006 | [#172](https://github.com/pchemguy/SQLiteInfoSchema/issues/172) | Phase 15 includes a delivery milestone and a final review and release milestone. |
| FDOCS-007 | [#173](https://github.com/pchemguy/SQLiteInfoSchema/issues/173) | Reuse the main layout for the implementation, stats and activation suites, and README. |
| FDOCS-008 | [#171](https://github.com/pchemguy/SQLiteInfoSchema/issues/171) | T-059 through T-061 have ordered dependencies and verification. |
| FDOCS-009 | [#174](https://github.com/pchemguy/SQLiteInfoSchema/issues/174) | Whole-package QC passed for the approved brief, contract and delivery plan. |
