# SQL configuration for system-object filtering

Each activated Info Schema companion contains a writable `"~config"` table. An application can include SQLite system tables and indexes by setting the `hide_system` property to integer `0`. Setting it to integer `1` or leaving the property absent hides names matching `GLOB 'sqlite_*'`. This preserves existing results for consumers that leave the setting at its default.

The configuration table has a TEXT primary key with `ON CONFLICT REPLACE` and a value column that preserves SQL storage classes. `hide_system` accepts only integers `0` and `1`. A plain `INSERT` sets or replaces the property.

```sql
INSERT INTO information_schema."~config"(property, value)
VALUES ('hide_system', 0);
```

The companion's `"~tables"` and `"~indexes"` helpers read the setting from their own companion and apply it to the selected catalog schema. Their public views use `main`. The companion's `"~stats"` continues to count the helper rows for the selected schema, so its counts match the listings. The public `stats` view uses `main`. The full catalog and independent named providers retain their existing behavior.

The setting follows SQLite transactions and savepoints. Reads on the same connection see changes in the current transaction, and rollback restores the previous value. The setting is specific to the attached in-memory companion and returns to the default on detachment and fresh activation. `isa()` retains its existing arguments and activation behavior, including the no-op on an already active companion.

Verification covers first and repeated inserts, invalid values, default and reset behavior, rollback, custom companion aliases and view prefixes, and helper scans of attached target schemas. Check table and index results against stats counts with `trusted_schema` both on and off.
