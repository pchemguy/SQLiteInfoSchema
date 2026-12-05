# Delivery plan for companion relation metadata

Deliver the feature in one phase using the existing providers, cursor contract, and repository layout.

## Phase 1 — Companion table and view metadata

| Milestone | Deliverable and exit evidence | Prerequisite |
| --- | --- | --- |
| 1.1 Companion relation metadata | Extend the two helpers, preserve public and independent projections, and exercise metadata, filtering, attached schemas, stats, trust settings, and authorization. Update public usage and reference SQL. | Existing activation, named providers, catalog and stats behavior. |
| 1.2 Phase review | Compare the delivered behavior with the approved contracts, verify the rebuilt library and shell, check the source and checksum package, and incorporate the accepted delta. | Milestone 1.1 complete with verified tests and tracking closure. |

## Repository layout and distribution

Keep the changes in `src/infoschema.c`, catalog and activation checks under `infoschema/tests/`, and usage and comparison SQL in `README.md` and `docs/dev/spec/shortcuts.md`. Use the existing GCC and MSVC build paths. Rebuild and run the Linux suite with startup activation enabled and compiled out. Distribute the tracked source as `infoschema.c` with `infoschema.c.sha256` after integration on `main`.
