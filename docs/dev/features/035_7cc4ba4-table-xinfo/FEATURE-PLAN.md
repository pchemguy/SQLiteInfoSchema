# Delivery plan for companion table column metadata

## Phase 1 — Companion table xinfo

| Milestone | Deliverable and exit evidence | Prerequisite |
| --- | --- | --- |
| 1.1 Companion table xinfo | Register and activate the two-input helper, implement the native PRAGMA scan, update usage and verify native parity, schema selection, trust, and authorization. | Existing activation, named sources, schema selectors, and cursor lifecycle. |
| 1.2 Phase review | Verify the implemented contract and rebuilt runtimes, check the release source and checksum, and incorporate the accepted documentation delta. | Milestone 1.1 complete with verified tests and tracking closure. |

## Repository layout and distribution

Extend `src/infoschema.c` and the existing catalog and activation checks in `infoschema/tests/`. Document usage in `README.md` and `docs/dev/spec/shortcuts.md`. Reuse the existing build hooks and rebuild and test Linux with startup activation enabled and compiled out. Integrate the accepted documentation delta and publish the tracked source as `infoschema.c` with `infoschema.c.sha256` from `main`.
