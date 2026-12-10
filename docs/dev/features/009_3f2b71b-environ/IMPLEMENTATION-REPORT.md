# Campaign 009 — Optional environment inventory

[T-006](https://github.com/pchemguy/SQLiteInfoSchema/issues/35) delivers the helper, public view, guard and isolated tests. [T-007](https://github.com/pchemguy/SQLiteInfoSchema/issues/36) verifies the phase and incorporates the [approved feature](FEATURE.md) into the [project contract](../../SPEC.md), [architecture](../../ARCHITECTURE.md), [components](../../DECOMPOSITION.md), [plan](../../PLAN.md), [tasks](../../TASKS.md) and [README](../../../../README.md). The canonical reference SQL remains the baseline for the 18 SQL-backed views.

The [phase checks](PHASE-REPORT.md) passed. The opt-in makes process secrets accessible to stored SQL. Production hosts should enable this only for trusted workloads. Native Windows and macOS execution remains unverified.

The release target is 0.4.0. The archived source at 81301bd matches the tested file. The release inputs are `infoschema.c` and its SHA-256 sidecar. Expected source digest is `df76be3cda6a2ffd9e0cbc398c00e0d58387e5d8cb19d32bba96973307fc086b`.
