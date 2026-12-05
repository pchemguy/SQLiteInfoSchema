# Revision 032 verification

## V-001 — Rename the SQL module

The SQL module is registered as `infoschema_helper`. Generated companion definitions and SQL-facing diagnostic prefixes use the same name as registration. Updated the public SQL examples, migration instructions, current project documents and test consumers. The native SQLite PRAGMA names, including `pragma_schema_version`, are unchanged.

The baseline GCC build from `e42e1bf` passed all 201 tests. After the rename, the activation, consumer surface, and cursor test modules passed all 103 tests in each Linux build. Those checks include registration, companion SQL, persisted views and triggers with both trust settings, native callback and fault checks, and rejection of the retired module in direct SQL and in `CREATE VIRTUAL TABLE`.
