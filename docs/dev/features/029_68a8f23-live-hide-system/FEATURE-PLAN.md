# Delivery plan for live system-object visibility

Deliver the [feature specification](FEATURE-SPEC.md) through the existing activation and provider components in the [component design](FEATURE_DECOMPOSITION.md). The feature builds on the typed catalogs and companion already delivered under the [main plan](../../PLAN.md). It uses the existing [repository layout](../../layout.md).

## Phase 1 — Live visibility and matching catalog statistics

The phase delivers one usable change. A caller can toggle system tables and indexes on an active companion, and the stats counts agree with the resulting listings. These behaviors belong in the same delivery milestone because publishing either in isolation could make stats disagree with the helper results.

| Milestone | Deliverable and exit evidence | Prerequisite |
| --- | --- | --- |
| 1.1 Live filter and helper-backed stats | Demonstrate changing `hide_system` both ways on a single attachment. Compare public views with `main` and direct helper calls with the selected attached schema. Check the four catalog counts against the actual helpers and preserve stats key order and value types. Exercise invalid settings, repeated activation, detach and recreate, independent connections and named providers, both trust settings, and helper read failures and recovery. Update user-facing examples and record focused and regression verification. | Existing companion, catalog and stats providers. |
| 1.2 Phase review | Verify the complete behavior on the custom SQLite build from the shell and Python, including persisted SQL and the existing native regression checks. Confirm the full scope against the accepted specification, resolve blockers, and record the phase report and remaining verification limits. | Milestone 1.1 completed and closed. |

Show the maintainer the same catalog before and after toggling the filter, with matching counts in each mode. Include distinct objects in `main` and `aux` so the demonstration distinguishes public view behavior from direct helper overrides. This is the point to resolve usability or compatibility findings before phase integration.

## Integration and distribution

Integrate the verified phase into `main` with its settled contracts and task evidence. Verify the integrated result using the custom SQLite build and record the toolchain, loaded runtime, and native checks actually run. Record unavailable platform checks separately.

Follow the [main distribution plan](../../PLAN.md#integration-verification-and-distribution) for the phase release. Package the reviewed source as `infoschema.c` with `infoschema.c.sha256`, exercise the package-name and content checks, and publish from the verified default-branch commit.
