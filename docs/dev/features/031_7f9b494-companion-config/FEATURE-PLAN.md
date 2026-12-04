# Delivery plan for companion configuration

Deliver the [feature specification](FEATURE-SPEC.md) through the existing activation and catalog providers in the [component design](FEATURE_DECOMPOSITION.md). Use the existing [main plan](../../PLAN.md) and [repository layout](../../layout.md).

## Phase 1 — SQL-controlled system-object filtering

| Milestone | Deliverable and exit evidence | Prerequisite |
| --- | --- | --- |
| 1.1 Companion configuration and filter | Create the config table during activation, switch the typed scans using the current SQL value, and verify listings and helper-backed stats together. Exercise numeric writes, defaults, alias and schema scope, trust settings, transaction behavior, and activation failure cleanup. Provide usage and reference SQL examples. | Existing companion activation, typed catalogs, and stats. |
| 1.2 Phase review | Verify the full contract, the rebuilt custom SQLite shell and library, and the source package. Incorporate the accepted design, contracts and completed task evidence into the main documents. | Milestone 1.1 completed and closed. |

The demonstration creates distinct system objects in `main` and `aux`, then toggles the setting using plain inserts. The public views stay on `main` and the qualified helpers and stats agree for each selected schema. Verify the prior setting after rollback and the default after starting a fresh companion.

## Repository layout and distribution

Keep the activation and scan changes in `src/infoschema.c`. Place behavior and lifecycle regression checks in the existing Python test modules under `infoschema/tests/`. Maintain usage in `README.md` and independent comparison SQL in `docs/dev/spec/shortcuts.md`. These paths follow the existing build and test ownership.

Run the full suite with startup activation enabled and compiled out when available. Integrate the verified phase into `main` with its settled contracts and task evidence. Follow the [distribution plan](../../PLAN.md#integration-verification-and-distribution) for the phase release and verify the tracked `infoschema.c` and its checksum.
