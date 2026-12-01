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

## Scope and first checkpoint

One interactive documentation pass covers the new module. The opening stops at maintainer review of the feature brief under [FDOCS-002](https://github.com/pchemguy/SQLiteInfoSchema/issues/64). The maintainer supplied the SQL, spelling and registration priority. The returned `rowid` belongs to the source catalog row. The existing modules and their contracts supply the compatibility baseline.

## Stage evidence

| Stage | Source and verification |
| --- | --- |
| FDOCS-001 | Compared the [registration loop and cursor](https://github.com/pchemguy/SQLiteInfoSchema/blob/47cded7088b8e5c58c4a16c21c31be8058c832a0/src/infoschema.c), [SQL contract](https://github.com/pchemguy/SQLiteInfoSchema/blob/47cded7088b8e5c58c4a16c21c31be8058c832a0/docs/dev/SPEC.md) and [native reference queries](https://github.com/pchemguy/SQLiteInfoSchema/blob/47cded7088b8e5c58c4a16c21c31be8058c832a0/docs/dev/spec/shortcuts.md). On the released custom SQLite 3.55.0, confirmed all eleven prefixed modules and the availability of the supplied native query. Its first column returned catalog rowids `7, 5, 1, 8, 6` in the requested sorted fixture. The query included `sqliteXsample`, excluded SQLite’s internal names and objects in `temp` and an attachment, and reflected DDL rollback. Both the [cursor probe](https://github.com/pchemguy/SQLiteInfoSchema/blob/47cded7088b8e5c58c4a16c21c31be8058c832a0/infoschema/tests/native/cursor.c) and [fault probe](https://github.com/pchemguy/SQLiteInfoSchema/blob/47cded7088b8e5c58c4a16c21c31be8058c832a0/infoschema/tests/native/faults.c) currently use definition slot zero for their function fixture. Verified the [existing provenance setup](https://github.com/pchemguy/SQLiteInfoSchema/blob/47cded7088b8e5c58c4a16c21c31be8058c832a0/AI_DISCLOSURE.md) and all nine [tracked stages](https://github.com/pchemguy/SQLiteInfoSchema/milestone/20) against the [pinned template](https://github.com/pchemguy/SQLiteInfoSchema/blob/47cded7088b8e5c58c4a16c21c31be8058c832a0/.agents/plugins/sdd-manager/assets/FEATURE_DOCS_TASKS_TEMPLATE.md) before creating the preparation branch. |
| FDOCS-002 | The [feature brief](FEATURE.md), Git blob `4550c2385f4072e8274cc31b53a202a89dc150dd`, preserves the supplied SQL verbatim, makes the native catalog rowid visible, and puts the unprefixed public name first within Info Schema registration. Technical review checked the exact text, filter, scope, row order and the distinction between registration order and the alphabetically sorted `is_mods` inventory. The proposed release is v0.7.0, an additive minor release after implementation and integration. The brief awaits [maintainer review #64](https://github.com/pchemguy/SQLiteInfoSchema/issues/64). |
