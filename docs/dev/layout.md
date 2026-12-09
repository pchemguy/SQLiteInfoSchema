# Repository layout

| Path | Responsibility |
| --- | --- |
| src/infoschema.c | Distributable C source. The embedded header holds constants, SQL and standard callback declarations. The implementation owns registration, scanning and activation. |
| infoschema/tests/ | Pytest scenarios and a local copy of the baseline schema. Exercise the built extension through SQLite. |
| docs/ai-logs/reflection/info_schema_fixed_sqlite.sql | Reference SELECTs for inventory parity. |
| docs/ai-logs/test-schema/schema.sql | Source for the test fixture. |
| README.md | Build, load, activate and query the extension. |
| VERSION and RELEASE-NOTES.md | Source release version and user-facing changes. |
| docs/dev/ | Design, contracts, implementation tasks and verification records. |
