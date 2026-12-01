# Info Schema virtual tables in stored views and triggers

Applications that set `PRAGMA trusted_schema=OFF` should be able to use every Info Schema shortcut in a persistent view or trigger. For example, a stored view over `funcs` should report the functions registered on the connection that reads the view. Reading it after reopening the database should work on a fresh connection with Info Schema registered. A trigger should likewise be able to read a shortcut when it fires.

## Virtual table configuration

All registered shortcuts share the same `sqlite3_module`. When SQLite connects a table instance, its `infoschemaConnect` callback calls `sqlite3_vtab_config(db, SQLITE_VTAB_INNOCUOUS)` with the supplied connection. A configuration failure returns its SQLite result code and leaves the output table pointer empty. Each shortcut is eponymous-only and read-only, with a null `xCreate` callback. The application controls the connection’s `trusted_schema` setting. [Shared module](../../../../src/infoschema.c) · [SQLite virtual table configuration](https://sqlite.org/c3ref/vtab_config.html)

## Observable behavior and trust

- With `trusted_schema` explicitly set to either `OFF` or `ON`, reading a shortcut through a persistent view or a firing trigger should produce the same result as its direct query on that connection. The [shortcut reference](../../spec/shortcuts.md) defines the columns, values, ordering and database scope.
- The declaration allows stored SQL to read reflection data, including attached database paths from `databases`, stored DDL from the catalog shortcuts and connection-local registrations from `funcs`. A read denied by the connection’s authorizer must propagate as an error.
- Before marking every shortcut innocuous, review what each backing query can reveal or invoke. The implementation uses named PRAGMA sources and SQL functions on the caller’s connection. The review must account for name shadowing and application-provided functions as well as writes. Any shortcut for which the declaration cannot be justified needs a maintainer decision before delivery. [SQLite’s innocuousness contract](https://sqlite.org/c3ref/c_vtab_constraint_support.html#sqlitevtabinnocuous) · [Trusted schema](https://sqlite.org/pragma.html#pragma_trusted_schema)
