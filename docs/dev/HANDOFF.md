# SQLite Info Schema handoff

Revision `014_f624647` adds per-query catalog selection to `pragma_schema('aux')` and `information_schema._catalog('aux')` through the same module. The revision was prepared for integration into `main`.

- The [specification](SPEC.md#catalog-queries-and-named-instances) describes query arguments and named creation defaults.
- The [revision report](reviews/014_f624647-catalog-query-arguments/REVISION-REPORT.md) records 117 passing tests on each of two Linux builds. One enables automatic activation and the other compiles it out.
- The [Phase 10 archive](features/013_4b91683-single-module-infoschema/README.md) records the preceding v0.12.0 activation path.

## Revision 015 opening

Add automated coverage of direct `pragma_schema('main')` calls in stored views under both trust settings. [Revision plan](reviews/015_7c3e7f0-pragma-schema-stored-views/REVISION-PLAN.md)
