# SQLite Info Schema v0.20.0

- Set integer `hide_system` in the companion's `"~config"` table. A plain `INSERT` sets or replaces the property. Use `0` to show tables and indexes named `sqlite_*`, and `1` or an absent property to hide them. Configuration writes follow SQLite transactions.
- The companion stats count the same helper rows as the table and index listings. Public views read `main`, and direct helper calls can select an attached schema.
- `isa([name [, prefix]])` accepts zero, one, or two arguments. To migrate a three-argument call from v0.19.0, activate with the desired name and prefix, then set the property with SQL. The prefix applies only to public views.

```sql
INSERT INTO information_schema."~config"(property, value) VALUES ('hide_system', 0);
```

The release includes `infoschema.c` and `infoschema.c.sha256`. All 201 tests passed at both pytest roots with Linux GCC builds with startup activation enabled and compiled out. Windows native verification was unavailable.
