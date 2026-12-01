# Preparation for `main_sqlite_schema`

## Request and baseline

The maintainer requested a virtual table named `main_sqlite_schema`, registered first and without an `is_` prefix. Its source is `main.sqlite_schema`. The requested query projects `rowid, type, name, tbl_name, sql`, filters with `name NOT GLOB 'sqlite_*'`, and orders by `type, tbl_name, name`.

| Item | Record |
| --- | --- |
| Campaign | `003_47cded7` |
| Baseline | [`main` at `47cded7088b8e5c58c4a16c21c31be8058c832a0`](https://github.com/pchemguy/SQLiteInfoSchema/commit/47cded7088b8e5c58c4a16c21c31be8058c832a0), following the [v0.6.0 release](https://github.com/pchemguy/SQLiteInfoSchema/releases/tag/v0.6.0). The intervening commits add an exploration note under `docs/ai-logs/`. The extension source matches the release. |
| Preparation and target | `design-docs/003_47cded7-main-sqlite-schema` into `main` |
| Intended implementation branch | `feature/003_47cded7-main-sqlite-schema` from the verified preparation merge, if implementation is authorized |
| Reserved archive | `docs/dev/features/003_47cded7-main-sqlite-schema/` |
| Tracking | [Preparation milestone 20](https://github.com/pchemguy/SQLiteInfoSchema/milestone/20) and nine documentation issues, [#63](https://github.com/pchemguy/SQLiteInfoSchema/issues/63) through [#71](https://github.com/pchemguy/SQLiteInfoSchema/issues/71) |
| Stage ownership | [Feature documentation tasks](FEATURE_DOCS_TASKS.md) |

## Documentation pass and approval

The opening used interactive review. When asked to review the published brief, the maintainer replied “Yes. switch to autodoc”. This accepts the brief and selects one autodoc pass for the same catalog feature. The architecture and component assessments, specification, delivery strategy, layout and implementation tasks through FDOCS-008 are preapproved for this pass. Technical reviews still apply. The pass stops before [final package review #71](https://github.com/pchemguy/SQLiteInfoSchema/issues/71).

## Stage evidence

| Stage | Source and verification |
| --- | --- |
| FDOCS-001 | Compared the [registration loop and cursor](https://github.com/pchemguy/SQLiteInfoSchema/blob/47cded7088b8e5c58c4a16c21c31be8058c832a0/src/infoschema.c), [SQL contract](https://github.com/pchemguy/SQLiteInfoSchema/blob/47cded7088b8e5c58c4a16c21c31be8058c832a0/docs/dev/SPEC.md) and [native reference queries](https://github.com/pchemguy/SQLiteInfoSchema/blob/47cded7088b8e5c58c4a16c21c31be8058c832a0/docs/dev/spec/shortcuts.md). On the released custom SQLite 3.55.0, confirmed all eleven prefixed modules and the availability of the supplied native query. Its first column returned catalog rowids `7, 5, 1, 8, 6` in the requested sorted fixture. The query included `sqliteXsample`, excluded SQLite’s internal names and objects in `temp` and an attachment, and reflected DDL rollback. Both the [cursor probe](https://github.com/pchemguy/SQLiteInfoSchema/blob/47cded7088b8e5c58c4a16c21c31be8058c832a0/infoschema/tests/native/cursor.c) and [fault probe](https://github.com/pchemguy/SQLiteInfoSchema/blob/47cded7088b8e5c58c4a16c21c31be8058c832a0/infoschema/tests/native/faults.c) currently use definition slot zero for their function fixture. Verified the [existing provenance setup](https://github.com/pchemguy/SQLiteInfoSchema/blob/47cded7088b8e5c58c4a16c21c31be8058c832a0/AI_DISCLOSURE.md) and all nine [tracked stages](https://github.com/pchemguy/SQLiteInfoSchema/milestone/20) against the [pinned template](https://github.com/pchemguy/SQLiteInfoSchema/blob/47cded7088b8e5c58c4a16c21c31be8058c832a0/.agents/plugins/sdd-manager/assets/FEATURE_DOCS_TASKS_TEMPLATE.md) before creating the preparation branch. |
| FDOCS-002 | The maintainer accepted the [published brief](https://github.com/pchemguy/SQLiteInfoSchema/blob/243362195b51bb544f39ddf8bb94125fad7a2e71/docs/dev/FEATURE.md), blob `4550c2385f4072e8274cc31b53a202a89dc150dd`, and explicitly switched this campaign to autodoc. The approved SQL exposes the source rowid and the single unprefixed module registers first. The proposed additive release is v0.7.0. [Brief review #64](https://github.com/pchemguy/SQLiteInfoSchema/issues/64) |
| FDOCS-003 | Reuse the [registration and scan architecture](ARCHITECTURE.md) (blob `3d117f4abf30586e8f6fedc4508c5127eba86e3e`). Traced the [registration loop, constructor and cursor](../../src/infoschema.c) (`7b46c66a4e3247113ffa417f06bf9f124b9ef88c`): the first definition determines the first `sqlite3_create_module` call, an error returns immediately, and each cursor prepares its fixed SQL on the caller’s handle. The approved module needs one more definition in this path. Its scope is fixed by `main.sqlite_schema`; the extension only registers the module when a connection opens. The existing per-type queries keep their independent selection rules. The component assessment owns the new visible `rowid` and fixtures that currently assume `is_funcs` is first. [Architecture assessment #65](https://github.com/pchemguy/SQLiteInfoSchema/issues/65) |
| FDOCS-004 | The [component design](FEATURE_DECOMPOSITION.md) adds the definition and separates its ordinary visible `rowid INTEGER` from the existing scan counter. Source review covered the shared cursor, both slot-zero native fixtures and the independent SQL comparison. On custom SQLite 3.55.0 a view over the reference reported the five expected types, and an existing virtual table with a declared `rowid` returned a column value of 4 for an intrinsic row identifier of 91. [Component assessment #66](https://github.com/pchemguy/SQLiteInfoSchema/issues/66) |
