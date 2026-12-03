# SQLite Info Schema handoff

The catalog-only feature campaign `013_4b91683` completed its autodoc pass through FDOCS-008 on `design-docs/013_4b91683-single-module-infoschema`. It starts from `4b9168378817658ad286d41f637daa87ccf7b9f5` (v0.11.0) and targets `main`.

The [approved feature](FEATURE.md) adds `pragma_schema` and activates `_catalog` before the `main_schema` view. Existing `is__*` shortcuts remain available. The [preparation record](FEATURE_PREPARATION.md) links the approved design, specification, delivery plan, tasks, and stage evidence.

Whole-package review is the next checkpoint. It precedes the preparation merge and Phase 10 activation. [Open package review issue](https://github.com/pchemguy/SQLiteInfoSchema/issues/112) · [Preparation milestone](https://github.com/pchemguy/SQLiteInfoSchema/milestone/29)
