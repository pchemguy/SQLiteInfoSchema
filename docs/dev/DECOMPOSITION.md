# Components and interfaces

| Owner | Interface and lifetime |
| --- | --- |
| Initialization | The loadable entry sqlite3_infoschema_init(db, err, api) initializes the extension API. The core entry sqlite3InfoschemaInit(db) uses SQLite directly. Both delegate to the same registration code. |
| Activation | isa(), isa(schema), isa(schema, suffix) share one per-connection record containing the last successfully activated schema name and view suffix. SQL omitted arguments, NULLs and empty strings resolve independently. Autoactivation reads the startup naming variables independently. |
| Template data | Immutable descriptors associate each fixed module name with its virtual table declaration, complete SELECT and complete public CREATE VIEW. Identifier slots occur in view DDL and in SELECTs that read companion views. |
| Virtual table | xConnect declares the descriptor's result columns and configures SQLITE_VTAB_INNOCUOUS. xCreate and write callbacks are absent. xBestIndex offers a full scan. |
| Cursor | xOpen allocates a scan. xFilter prepares or resets its statement, xNext steps, xEof reports completion, xColumn forwards a SQLite value, xRowid numbers scan positions and xClose finalizes resources. |
| Ownership | SQLite owns the activation record as connection client data. The SQL function borrows it. Module descriptors have static lifetime. Independent cursors own their prepared statements. Activation removes its own incomplete attachment on failure and preserves existing attachments. |

Build-time SQL lives above the implementation in the embedded header section, alongside callback prototypes and limits. Identifier validation precedes fixed-width substitution into a writable copy.
