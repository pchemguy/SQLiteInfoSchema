# SQLite Info Schema handoff

Revision `014_f624647` is open at the planning checkpoint. [Revision plan](reviews/014_f624647-catalog-query-arguments/REVISION-PLAN.md)

## Scope and next checkpoint

Add per-query schema selection to `information_schema._catalog('aux')` and `pragma_schema('aux')` through the existing module. The next checkpoint is the governing [specification](SPEC.md) proposal and applicable design updates. GitHub tracking remains enabled for eligible implementation phases.

## Branches and baseline

- Working branch is `revision/014_f624647-catalog-query-arguments`.
- Creation parent and integration target are `main` at branch-off commit `f62464749404e658556bd36de16342d582874ec5`.
- The integrated Phase 10 catalog work is the baseline. Its [campaign archive](features/013_4b91683-single-module-infoschema/README.md) records the verified v0.12.0 activation path.
