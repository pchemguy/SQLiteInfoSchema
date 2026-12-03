# Schema-aware catalog helpers

Migrate the companion `tables`, `views`, `indexes`, and `triggers` views to local `pragma_schema` instances. Each helper lists one object type from the selected schema on the calling connection.

## SQL interface

The proposed companion helper names are `_tables`, `_views`, `_indexes`, and `_triggers`. Each accepts a schema name at query time. Use the default companion to illustrate the interface.

```sql
SELECT * FROM information_schema._tables('aux');
SELECT * FROM information_schema._views(NULL);
SELECT * FROM information_schema._indexes('');
SELECT * FROM information_schema._triggers();
```

The last three calls select `main`. The same default applies to all four helpers when the schema argument is omitted, SQL NULL, or empty text. Explicit schema names can be bound parameters. Reuse the catalog helper's treatment of schema names and errors, including names that require quoting, missing schemas, and denied reads.

The existing public views still list `main` under their current names and configured view prefix. Preserve their columns, ordering and filters, including the `sqlite_*` exclusions for tables and indexes. Preserve the existing `is__*` shortcuts and their consumers.

## Verification

Compare the helpers with direct catalog reads on `main`, `temp`, and an attached schema. Cover default argument forms, explicit and bound names, native SQL NULL values wherever the existing filters allow them, live changes and rollback, the public view prefix, both trust settings, and authorization failure and recovery.
