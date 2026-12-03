# Add companion views for the catalog virtual tables

Campaign `011_15155e5` starts from `15155e5c4cc9a43fea0c84e2d8a9748cf1be6910` on `revision/011_15155e5-catalog-companion-views` and targets `main`. [GitHub issue #104](https://github.com/pchemguy/SQLiteInfoSchema/issues/104)

## Scope

**V-001.** Keep `is__tables`, `is__views`, `is__indexes`, and `is__triggers` registered. Remove the four catalog predicate macros `INFOSCHEMA_TABLES`, `INFOSCHEMA_VIEWS`, `INFOSCHEMA_INDEXES`, and `INFOSCHEMA_TRIGGERS`. Inline the predicates in the queries that use them. Both `is__tables` and `is__indexes` apply `name NOT GLOB 'sqlite_*'` in their backing SQL. The table filter already exists and the index filter excludes automatic indexes from the shortcut. The full catalog still exposes those rows. Keep the existing statistics predicates when inlining them, including the full catalog index count.

**V-002.** Generate each companion view from its matching virtual table. Apply the effective attachment name and view prefix from `isa()`. Preserve the explicit projections and sort order below.

```sql
CREATE VIEW info_name.info_prefix_tables AS
SELECT name, sql FROM is__tables ORDER BY name;

CREATE VIEW info_name.info_prefix_views AS
SELECT name, sql FROM is__views ORDER BY name;

CREATE VIEW info_name.info_prefix_indexes AS
SELECT name, tbl_name, sql FROM is__indexes ORDER BY tbl_name, name;

CREATE VIEW info_name.info_prefix_triggers AS
SELECT name, sql FROM is__triggers ORDER BY name;
```

**V-003.** Update the current SQL specification, shortcut reference, README, and affected project documents and tests. Document the changed result of `is__indexes` for direct callers and SQL stored in views or triggers.

## Verification

- Compare direct virtual table results with their companion views under both trust settings. Cover default and custom attachment names and prefixes, and explicit activation when automatic startup is disabled.
- Verify that tables omit `sqlite_sequence`, indexes omit `sqlite_autoindex_*`, and both include eligible user objects whose names begin with `sqliteX`. Check the requested projections and ordering for all four pairs.
- Check that the four virtual tables remain registered and reflect live changes in the main schema, including transaction rollback and isolation from temp or attached objects. Verify that raw catalog access still exposes internal entries and that statistics retain their existing counts. Run the existing custom SQLite build matrix before integration.

The opening checkpoint ends after publication of this plan. Product changes begin at the implementation checkpoint.
