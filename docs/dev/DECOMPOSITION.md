# Components and interfaces

| Owner | Interface and lifetime |
| --- | --- |
| Initialization | The loadable entry sqlite3_infoschema_init(db, err, api) initializes the extension API. The core entry sqlite3InfoschemaInit(db) uses SQLite directly. Both delegate to the same registration code. |
| Activation | isa(), isa(schema), isa(schema, suffix) share one per-connection record containing the last successfully activated schema name and view suffix. SQL omitted arguments, NULLs and empty strings resolve independently. Autoactivation reads the startup naming variables independently. |
| Template data | Immutable descriptors associate each fixed module name with its virtual table declaration, complete public CREATE VIEW and either a SELECT or the optional native module. Identifier slots occur in view DDL and in SELECTs that read companion views. |
| Autoextension registry | `misc_ext_init.c` defines `SQLITE_AUTOEXT_LIST` before `infoschema.c` in the amalgamation. `IS_AUTOEXT_JSON` adds built-in names and array brackets. The guarded `autoextView` template shares view creation and cleanup with the live inventories. |
| Virtual table | xConnect declares the descriptor's result columns and configures SQLITE_VTAB_INNOCUOUS. xCreate and write callbacks are absent. xBestIndex offers a full scan. |
| Environment cursor | xFilter copies the Windows wide block as UTF-8, the macOS runtime vector or the POSIX environment. xNext advances to the next named entry. xColumn returns a name or formats the requested value. The cursor releases its snapshot on refilter or close. |
| Engine image | `infoschemaInit` binds the host API table or core anchor. `sqlitePathSql` uses Windows module lookup and UTF-8 conversion, or `dladdr` on supported Unix platforms. The guarded stats term shares this result. |
| SQL cursor | xOpen allocates a scan. xFilter prepares or resets its statement, xNext steps, xEof reports completion, xColumn forwards a SQLite value, xRowid numbers scan positions and xClose finalizes resources. |
| Ownership | SQLite owns the activation record as connection client data. `isa` borrows it. Module descriptors have static lifetime. Independent cursors own their prepared statements or native snapshots. Activation removes its own incomplete attachment on failure and preserves existing attachments. |

Build-time SQL lives above the implementation in the embedded header section, alongside callback prototypes and limits. Identifier validation precedes fixed-width substitution into a writable copy.
