# SQLite Info Schema handoff

Revision `015_7c3e7f0` verifies that all four direct `pragma_schema` forms that select `main` work in stored views in both `main` and an attached `information_schema`, under either trust setting. The revision is ready for integration into `main`.

- The [revision report](reviews/015_7c3e7f0-pragma-schema-stored-views/REVISION-REPORT.md) records 125 passing tests per Linux build, with automatic activation enabled and compiled out.
- The [specification](SPEC.md#catalog-queries-and-named-instances) describes how catalog queries select the database to inspect.
