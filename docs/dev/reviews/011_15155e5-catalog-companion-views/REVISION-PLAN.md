# Replace catalog shortcuts with companion views

Campaign `011_15155e5` starts from `15155e5c4cc9a43fea0c84e2d8a9748cf1be6910` on `revision/011_15155e5-catalog-companion-views` and targets `main`. [GitHub issue #104](https://github.com/pchemguy/SQLiteInfoSchema/issues/104)

## Scope

**V-001.** Remove the `is__tables`, `is__views`, `is__indexes`, and `is__triggers` virtual table registrations. Generate the following views in the schema managed by `isa()`. Use the effective attachment name and view prefix.

```sql
CREATE VIEW info_name.info_prefix_tables AS
SELECT name, sql
FROM is__main_sqlite_schema
WHERE type='table' AND name NOT GLOB 'sqlite_*'
ORDER BY name;

CREATE VIEW info_name.info_prefix_views AS
SELECT name, sql
FROM is__main_sqlite_schema
WHERE type='view'
ORDER BY name;

CREATE VIEW info_name.info_prefix_indexes AS
SELECT name, tbl_name, sql
FROM is__main_sqlite_schema
WHERE type='index' AND name NOT GLOB 'sqlite_*'
ORDER BY tbl_name, name;

CREATE VIEW info_name.info_prefix_triggers AS
SELECT name, sql
FROM is__main_sqlite_schema
WHERE type='trigger'
ORDER BY name;
```

The catalog views reflect the main schema in the caller's transaction. The views for tables and indexes exclude the literal `sqlite_` prefix, including `sqlite_autoindex_*` entries in `indexes`. The catalog remains available through `is__main_sqlite_schema` and the companion `main_schema` view. The catalog filters for `is__stats` stay as defined for that virtual table.

**V-002.** Update the current project brief, architecture, component decomposition, specification, shortcut reference, and README where they describe the removed modules or generated views. Document replacements for application queries and the use of filtered `is__main_sqlite_schema` queries for persistent views or triggers that need the data.

## Verification

- Compare the generated views with the specified ordered projections from the main catalog under both trust settings. Cover default and custom attachment names and prefixes, and activation when automatic startup is disabled.
- Cover ordinary and SQLite-owned catalog entries, including `sqlite_sequence`, `sqlite_autoindex_*`, and user objects named with `sqliteX` to exercise the literal underscore. Check main-schema scope in the presence of temp and attached objects, and transactional visibility and rollback.
- Check that the four old module names are absent and update native registration and cursor tests to exercise the remaining modules. Verify that raw catalog access and statistics retain their behavior. Run the existing custom SQLite build matrix before integration.

The opening checkpoint ends after publication of this plan. Product changes begin at the implementation checkpoint.
