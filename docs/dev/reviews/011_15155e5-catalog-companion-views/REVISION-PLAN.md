# Add catalog and statistics companion views

Campaign `011_15155e5` starts from `15155e5c4cc9a43fea0c84e2d8a9748cf1be6910` on `revision/011_15155e5-catalog-companion-views` and targets `main`. [GitHub issue #104](https://github.com/pchemguy/SQLiteInfoSchema/issues/104)

## Scope

**V-001.** Keep `is__tables`, `is__views`, `is__indexes`, and `is__triggers` registered. Remove the four catalog predicate macros `INFOSCHEMA_TABLES`, `INFOSCHEMA_VIEWS`, `INFOSCHEMA_INDEXES`, and `INFOSCHEMA_TRIGGERS`. Inline the predicates in the queries that use them. Both `is__tables` and `is__indexes` apply `name NOT GLOB 'sqlite_*'` in their backing SQL. The table filter already exists and the index filter excludes automatic indexes from the shortcut. The full catalog still exposes those rows.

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

CREATE VIEW info_name.info_prefix_stats AS
SELECT name, value FROM is__stats;
```

**V-003.** Compute the ten counts in `is__stats` from the virtual tables below. Keep the existing keys, sequence, and calculation for rows 1–6. Count distinct function names and count rows for every other source.

| Key | Source |
| --- | --- |
| `database_count` | `is__databases` |
| `function_count` | `is__functions` |
| `collation_count` | `is__collations` |
| `module_count` | `is__modules` |
| `pragma_count` | `is__pragmas` |
| `compile_option_count` | `is__compile_options` |
| `table_count` | `is__tables` |
| `view_count` | `is__views` |
| `index_count` | `is__indexes` |
| `trigger_count` | `is__triggers` |

The counts inherit the source filters. In particular, `module_count` excludes names matching `is__*`, and `index_count` excludes names matching `sqlite_*`. The statistics virtual table stays directly queryable without the companion attachment.

**V-004.** Update the current SQL specification, shortcut reference, README, and affected project documents and tests. Document the changed result of `is__indexes`, the count sources, and the companion `stats` view.

## Verification

- Compare direct virtual table results with their companion views under both trust settings. Cover default and custom attachment names and prefixes, and explicit activation when automatic startup is disabled.
- Verify that tables omit `sqlite_sequence`, indexes omit `sqlite_autoindex_*`, and both include eligible user objects whose names begin with `sqliteX`. Check the requested projections and ordering for all four pairs.
- Check that the four virtual tables remain registered and reflect live changes in the main schema, including transaction rollback and isolation from temp or attached objects. Verify that raw catalog access still exposes internal entries and test each statistics count against its source virtual table. Cover distinct function names, filtered module and index counts, and the `stats` view under both trust settings. Recheck the existing same-name application table coverage because statistics now reference the shortcut names. Run the existing custom SQLite build matrix before integration.

The opening checkpoint ends after publication of this plan. Product changes begin at the implementation checkpoint.
