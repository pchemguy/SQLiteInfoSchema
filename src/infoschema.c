/*
** SQLite Info Schema exposes connection metadata and the catalog of main.
** Each connection can attach a private in-memory database (information_schema
** by default). Live inventories read eponymous virtual tables named
** infoschema_*. The optional autoexts view lists dispatched and built-in
** extensions selected at compile time.
** A SQL-backed scan runs its SELECT on the caller's connection, so it sees
** that connection's functions, attachments and visible schema changes.
**
** The embedded header holds the inventory SQL and shared module interface.
** The implementation below it handles scans, then attachment and registration.
*/


/************** Begin  candidate infoschema.h ******************************************/
#ifndef INFOSCHEMA_H
#define INFOSCHEMA_H

/* glibc exposes Dl_info only when requested before the first system header. */

#if defined(SQLITE_ENABLE_ENVIRON) && SQLITE_ENABLE_ENVIRON != 0
# if defined(__linux__) && !defined(_GNU_SOURCE)
#  define _GNU_SOURCE
# endif
#endif

#ifdef SQLITE_CORE
# include "sqlite3.h"
#else
# include "sqlite3ext.h"
  SQLITE_EXTENSION_INIT1
#endif

#if defined(_WIN32) && !defined(SQLITE_OMIT_INFOSCHEMA_AUTOACTIVATE)
# include <windows.h>
#endif

#include <stdlib.h>
#include <string.h>

#if defined(SQLITE_CORE) && defined(SQLITE_AMALGAMATION)
# define IS_MEMORY_DATABASE "file::memory:?mode=memory&cache=private"
#else
# define IS_MEMORY_DATABASE ":memory:"
#endif
#define IS_ATTACH_SQL "ATTACH '" IS_MEMORY_DATABASE "' AS "

#define IS_ACTIVATION_KEY "SQLiteInfoSchema.activation"
/*
** These two spellings are fixed-width slots in the SQL templates. IS_SCHEMA
** also names the default attachment. The default view suffix is empty.
*/
#define IS_SCHEMA "information_schema"
#define IS_SUFFIX "__demo"
#define IS_SCHEMA_WIDTH (sizeof(IS_SCHEMA) - 1)
#define IS_SUFFIX_WIDTH (sizeof(IS_SUFFIX) - 1)

/*
** One inventory pairs a fixed module name with its public view definition.
** tableDeclaration gives SQLite the column names and affinities. selectSql
** returns those columns in order for SQL-backed inventories. A native
** inventory supplies its own module instead of a SELECT.
*/
typedef struct {
    const char *moduleName;
    const char *tableDeclaration;
    const char *selectSql;
    const char *viewTemplate;
#if defined(SQLITE_ENABLE_ENVIRON) && SQLITE_ENABLE_ENVIRON != 0
    const sqlite3_module *nativeModule;
#endif
} Inventory;

/*
** One connected helper borrows the connection and its static descriptor.
** The SQLite base must be first so callbacks can cast the pointer back.
*/
typedef struct {
    sqlite3_vtab base;
    sqlite3 *db;
    const Inventory *inventory;
} InfoTable;

/*
** Each scan owns a statement positioned on its current row. Keeping it on
** the cursor allows two scans of the same helper to advance independently.
** SQLite receives a pointer to the leading base member.
*/
typedef struct {
    sqlite3_vtab_cursor base;
    sqlite3_stmt *rows;
    sqlite3_int64 rowid;
    int eof;
} InfoCursor;

/*
** Connection-owned client data shared by isa() and the inventory scans.
** The names describe the last successful activation and can outlive DETACH.
** registeredModules counts the successfully installed prefix of inventories[].
*/
typedef struct {
    char activeSchema[sizeof(IS_SCHEMA)];
    char activeSuffix[sizeof(IS_SUFFIX)];
    int registeredModules;
} Activation;

typedef enum {
    SCHEMA_NAME,
    VIEW_SUFFIX
} NameKind;

static int infoConnect(sqlite3 *db, void *aux, int argc, const char *const *argv,
                       sqlite3_vtab **out, char **pzErrMsg);
static int infoBestIndex(sqlite3_vtab *table, sqlite3_index_info *plan);
static int infoDisconnect(sqlite3_vtab *table);
static int infoOpen(sqlite3_vtab *table, sqlite3_vtab_cursor **out);
static int infoClose(sqlite3_vtab_cursor *base);
static int infoFilter(sqlite3_vtab_cursor *base, int idx, const char *name,
                      int argc, sqlite3_value **argv);
static int infoNext(sqlite3_vtab_cursor *base);
static int infoEof(sqlite3_vtab_cursor *base);
static int infoColumn(sqlite3_vtab_cursor *base, sqlite3_context *ctx, int column);
static int infoRowid(sqlite3_vtab_cursor *base, sqlite3_int64 *rowid);

/*
** SQL-backed helpers share these read-only callbacks. Leaving xCreate unset makes
** each helper eponymous-only: its registered module name is its SQL name.
*/
static const sqlite3_module infoModule = {
    .iVersion    = 1,
    .xConnect    = infoConnect,
    .xBestIndex  = infoBestIndex,
    .xDisconnect = infoDisconnect,
    .xOpen       = infoOpen,
    .xClose      = infoClose,
    .xFilter     = infoFilter,
    .xNext       = infoNext,
    .xEof        = infoEof,
    .xColumn     = infoColumn,
    .xRowid      = infoRowid,
};


#if defined(SQLITE_ENABLE_ENVIRON) && SQLITE_ENABLE_ENVIRON != 0
/*
** The process environment is a native inventory. Its cursor owns a packed
** sequence of UTF-8 name=value strings followed by an empty string. entry
** and delimiter point into that snapshot until the next filter or close.
*/
#ifdef _WIN32
# include <windows.h>
# include <wchar.h>
# include <limits.h>
# define PATH_LIST_SEP ';'
#else
# define PATH_LIST_SEP ':'
# ifdef __APPLE__
#  include <crt_externs.h>
# else
extern char **environ;
# endif
#endif

typedef struct {
    sqlite3_vtab_cursor base;
    char *snapshot;
    const char *entry;
    const char *delimiter;
    sqlite3_int64 rowid;
} EnvironCursor;

static int environOpen(sqlite3_vtab *table, sqlite3_vtab_cursor **out);
static int environClose(sqlite3_vtab_cursor *base);
static int environFilter(sqlite3_vtab_cursor *base, int idx, const char *name,
                         int argc, sqlite3_value **argv);
static int environNext(sqlite3_vtab_cursor *base);
static int environEof(sqlite3_vtab_cursor *base);
static int environColumn(sqlite3_vtab_cursor *base, sqlite3_context *ctx, int column);
static int environRowid(sqlite3_vtab_cursor *base, sqlite3_int64 *rowid);

/*
** Share infoConnect, including SQLITE_VTAB_INNOCUOUS. Enabling this module
** grants stored SQL access to the process environment even with trust off.
*/
static const sqlite3_module environModule = {
    .iVersion    = 1,
    .xConnect    = infoConnect,
    .xBestIndex  = infoBestIndex,
    .xDisconnect = infoDisconnect,
    .xOpen       = environOpen,
    .xClose      = environClose,
    .xFilter     = environFilter,
    .xNext       = environNext,
    .xEof        = environEof,
    .xColumn     = environColumn,
    .xRowid      = environRowid,
};

/*
** Locate the image containing SQLite. Only a bundled build can use an
** address in this file. A loadable extension must use the host API table.
*/
#if defined(__linux__)  || defined(__APPLE__)   || defined(__FreeBSD__) || \
    defined(__NetBSD__) || defined(__OpenBSD__) || defined(__DragonFly__)
# include <dlfcn.h>
# define IS_HAVE_DLADDR 1
#endif

#ifdef SQLITE_CORE
static const char sqlitePathAnchor = 0;
#endif

static const char sqlitePathName[] = "infoschema_sqlite_path";

static void sqlitePathSql(sqlite3_context *ctx, int argc, sqlite3_value **argv);

#endif /* SQLITE_ENABLE_ENVIRON */

/*
** Add each inventory here with its full SELECT and CREATE VIEW template.
** Use information_schema.<view>__demo for references to other public views.
** Keep main explicit in object-name PRAGMAs so a same-named TEMP object
** cannot supply columns, indexes or foreign keys for a main object.
*/
static const Inventory inventories[] = {
    {
        .moduleName       = "infoschema_collations",
        .tableDeclaration = "CREATE TABLE x(name TEXT)",
        .selectSql        =
            "SELECT name FROM pragma_collation_list ORDER BY name;",
        .viewTemplate     =
            "CREATE VIEW information_schema.collations__demo AS\n"
            "SELECT * FROM infoschema_collations;"
    },
    {
        .moduleName       = "infoschema_compile_options",
        .tableDeclaration = "CREATE TABLE x(name TEXT, value TEXT)",
        .selectSql        =
            "SELECT\n"
            "    iif(pos, substr(name, 1, pos - 1), name) AS name,\n"
            "    iif(pos, substr(name, pos + 1), NULL) AS value\n"
            "FROM (\n"
            "    SELECT compile_options AS name, instr(compile_options, '=') AS pos\n"
            "    FROM pragma_compile_options\n"
            ") AS raw\n"
            "ORDER BY name;",
        .viewTemplate     =
            "CREATE VIEW information_schema.compile_options__demo AS\n"
            "SELECT * FROM infoschema_compile_options;"
    },
    {
        .moduleName       = "infoschema_functions",
        .tableDeclaration =
            "CREATE TABLE x(name TEXT, builtin INTEGER, type TEXT, enc TEXT, "
            "narg INTEGER, flags INTEGER)",
        .selectSql        =
            "SELECT name, builtin, type, enc, narg, flags\n"
            "FROM pragma_function_list\n"
            "ORDER BY builtin, name, narg;",
        .viewTemplate     =
            "CREATE VIEW information_schema.functions__demo AS\n"
            "SELECT * FROM infoschema_functions;"
    },
    {
        .moduleName       = "infoschema_modules",
        .tableDeclaration = "CREATE TABLE x(name TEXT)",
        .selectSql        =
            "SELECT name\n"
            "FROM pragma_module_list\n"
            "WHERE name NOT GLOB 'pragma_*'\n"
            "ORDER BY name;",
        .viewTemplate     =
            "CREATE VIEW information_schema.modules__demo AS\n"
            "SELECT * FROM infoschema_modules;"
    },
    {
        .moduleName       = "infoschema_pragmas",
        .tableDeclaration = "CREATE TABLE x(name TEXT)",
        .selectSql        =
            "SELECT name FROM pragma_pragma_list ORDER BY name;",
        .viewTemplate     =
            "CREATE VIEW information_schema.pragmas__demo AS\n"
            "SELECT * FROM infoschema_pragmas;"
    },
    {
        .moduleName       = "infoschema_databases",
        .tableDeclaration = "CREATE TABLE x(seq INTEGER, name TEXT, file TEXT)",
        .selectSql        =
            "SELECT seq, name, file FROM pragma_database_list\n"
            "ORDER BY seq;",
        .viewTemplate     =
            "CREATE VIEW information_schema.databases__demo AS\n"
            "SELECT * FROM infoschema_databases;"
    },
    {
        .moduleName       = "infoschema_main_schema",
        .tableDeclaration = "CREATE TABLE x(type TEXT, name TEXT, tbl_name TEXT, sql TEXT)",
        .selectSql        =
            "SELECT s.type, s.name, s.tbl_name, s.sql\n"
            "FROM main.sqlite_schema AS s\n"
            "ORDER BY s.type, s.tbl_name, s.name;",
        .viewTemplate     =
            "CREATE VIEW information_schema.main_schema__demo AS\n"
            "SELECT * FROM infoschema_main_schema;"
    },
    /*
    ** Leave value untyped: version strings and integer counts share this column.
    */
    {
        .moduleName       = "infoschema_stats",
        .tableDeclaration =
            "CREATE TABLE x(name TEXT, value)",
        .selectSql        =
                      "SELECT 'sqlite_version',     sqlite_version()\n"
#if defined(SQLITE_ENABLE_ENVIRON) && SQLITE_ENABLE_ENVIRON != 0
            "UNION ALL SELECT 'sqlite_path',        infoschema_sqlite_path()\n"
#endif
            "UNION ALL SELECT 'source_id',          sqlite_source_id()\n"
            "UNION ALL SELECT 'schema_version',     schema_version       FROM pragma_schema_version\n"
            "UNION ALL SELECT 'application_id',     application_id       FROM pragma_application_id\n"
            "UNION ALL SELECT 'user_version',       user_version         FROM pragma_user_version\n"
            "UNION ALL SELECT 'journal_mode',       journal_mode         FROM pragma_journal_mode\n"
            "UNION ALL SELECT 'databases',          count(*)             FROM pragma_database_list\n"
            "UNION ALL SELECT 'functions_distinct', count(DISTINCT name) FROM pragma_function_list\n"
            "UNION ALL SELECT 'collations',         count(*)             FROM pragma_collation_list\n"
            "UNION ALL SELECT 'modules',            count(*)             FROM pragma_module_list WHERE name NOT GLOB 'pragma_*'\n"
            "UNION ALL SELECT 'pragmas',            count(*)             FROM pragma_pragma_list\n"
            "UNION ALL SELECT 'compile_options',    count(*)             FROM pragma_compile_options\n"
            "UNION ALL SELECT * FROM (\n"
            "    SELECT s.type || iif(s.type <> 'index', 's', 'es'), count(*)\n"
            "    FROM main.sqlite_schema AS s GROUP BY s.type ORDER BY s.type);",
        .viewTemplate     =
            "CREATE VIEW information_schema.stats__demo AS\n"
            "SELECT * FROM infoschema_stats;"
    },
    {
        .moduleName       = "infoschema_tables",
        .tableDeclaration =
            "CREATE TABLE x(tbl_name TEXT, type TEXT, ncol INTEGER, wr INTEGER, "
            "strict INTEGER, sql TEXT)",
        .selectSql        =
            "SELECT s.tbl_name, p.type, p.ncol, p.wr, p.strict, s.sql\n"
            "FROM pragma_table_list AS p\n"
            "JOIN main.sqlite_schema AS s ON p.name = s.name\n"
            "WHERE p.schema = 'main' AND s.type = 'table'\n"
            "ORDER BY p.type, s.tbl_name;",
        .viewTemplate     =
            "CREATE VIEW information_schema.tables__demo AS\n"
            "SELECT * FROM infoschema_tables;"
    },
    {
        .moduleName       = "infoschema_tables_nosqlite",
        .tableDeclaration =
            "CREATE TABLE x(tbl_name TEXT, type TEXT, ncol INTEGER, wr INTEGER, "
            "strict INTEGER, sql TEXT)",
        .selectSql        =
            "SELECT * FROM information_schema.tables__demo AS t\n"
            "WHERE t.tbl_name NOT GLOB 'sqlite_*'\n"
            "ORDER BY t.type, t.tbl_name;",
        .viewTemplate     =
            "CREATE VIEW information_schema.tables_nosqlite__demo AS\n"
            "SELECT * FROM infoschema_tables_nosqlite;"
    },
    {
        .moduleName       = "infoschema_tables_columns",
        .tableDeclaration =
            "CREATE TABLE x(tbl_name TEXT, cid INTEGER, name TEXT, type TEXT, "
            "\"notnull\" INTEGER, dflt_value TEXT, pk INTEGER, hidden TEXT)",
        .selectSql        =
            "SELECT t.tbl_name, c.cid, c.name, c.type, c.\"notnull\", c.dflt_value, c.pk,\n"
            "       CASE c.hidden\n"
            "           WHEN 0 THEN 'normal'\n"
            "           WHEN 1 THEN 'hidden'\n"
            "           WHEN 2 THEN 'dynamic'\n"
            "           WHEN 3 THEN 'stored'\n"
            "           ELSE        NULL\n"
            "       END AS hidden\n"
            "FROM information_schema.tables__demo AS t, pragma_table_xinfo(t.tbl_name, 'main') AS c;",
        .viewTemplate     =
            "CREATE VIEW information_schema.tables_columns__demo AS\n"
            "SELECT * FROM infoschema_tables_columns;"
    },
    {
        .moduleName       = "infoschema_views",
        .tableDeclaration =
            "CREATE TABLE x(tbl_name TEXT, type TEXT, ncol INTEGER, wr INTEGER, "
            "strict INTEGER, sql TEXT)",
        .selectSql        =
            "SELECT s.tbl_name, p.type, p.ncol, NULL AS wr, NULL AS strict, s.sql\n"
            "FROM pragma_table_list AS p\n"
            "JOIN main.sqlite_schema AS s ON p.name = s.name\n"
            "WHERE p.schema = 'main' AND s.type = 'view'\n"
            "ORDER BY p.type, s.tbl_name;",
        .viewTemplate     =
            "CREATE VIEW information_schema.views__demo AS\n"
            "SELECT * FROM infoschema_views;"
    },
    {
        .moduleName       = "infoschema_views_columns",
        .tableDeclaration =
            "CREATE TABLE x(tbl_name TEXT, cid INTEGER, name TEXT, type TEXT, "
            "\"notnull\" INTEGER, dflt_value TEXT, pk INTEGER, hidden TEXT)",
        .selectSql        =
            "SELECT v.tbl_name, c.cid, c.name, c.type, NULL AS \"notnull\", c.dflt_value, NULL AS pk, NULL AS hidden\n"
            "FROM information_schema.views__demo AS v, pragma_table_xinfo(v.tbl_name, 'main') AS c;",
        .viewTemplate     =
            "CREATE VIEW information_schema.views_columns__demo AS\n"
            "SELECT * FROM infoschema_views_columns;"
    },
    {
        .moduleName       = "infoschema_triggers",
        .tableDeclaration =
            "CREATE TABLE x(name TEXT, tbl_name TEXT, sql TEXT)",
        .selectSql        =
            "SELECT s.name, s.tbl_name, s.sql\n"
            "FROM main.sqlite_schema AS s\n"
            "WHERE s.type = 'trigger'\n"
            "ORDER BY s.tbl_name, s.name;",
        .viewTemplate     =
            "CREATE VIEW information_schema.triggers__demo AS\n"
            "SELECT * FROM infoschema_triggers;"
    },
    /*
    ** Keep the three JSON arrays in key-column order so matching positions
    ** describe the same index term. An expression term has a NULL column name.
    */
    {
        .moduleName       = "infoschema_indexes",
        .tableDeclaration =
            "CREATE TABLE x(tbl_name TEXT, name TEXT, \"unique\" INTEGER, "
            "origin TEXT, partial INTEGER, columns TEXT, \"desc\" TEXT, coll TEXT, "
            "sql TEXT)",
        .selectSql        =
            "WITH\n"
            "    index_list AS (\n"
            "        SELECT t.tbl_name, p.name, p.\"unique\", p.origin, p.partial\n"
            "        FROM\n"
            "            information_schema.tables__demo AS t,\n"
            "            pragma_index_list(t.tbl_name, 'main') AS p\n"
            "    ),\n"
            "    index_columns AS (\n"
            "        SELECT\n"
            "            il.tbl_name, il.name, il.\"unique\", il.origin, il.partial,\n"
            "            p.name AS columns, p.seqno, p.\"desc\", p.coll\n"
            "        FROM index_list AS il, pragma_index_xinfo(il.name, 'main') AS p\n"
            "        WHERE p.\"key\" = 1\n"
            "        ORDER BY il.tbl_name, p.name, p.seqno\n"
            "    ),\n"
            "    index_nosql AS (\n"
            "        SELECT ic.tbl_name, ic.name, ic.\"unique\", ic.origin, ic.partial,\n"
            "               json_group_array(ic.columns ORDER BY seqno) AS columns,\n"
            "               json_group_array(ic.\"desc\" ORDER BY seqno) AS \"desc\",\n"
            "               json_group_array(ic.coll ORDER BY seqno) AS coll\n"
            "        FROM index_columns AS ic\n"
            "        GROUP BY name\n"
            "    ),\n"
            "    indexes AS (\n"
            "        SELECT i.tbl_name, i.name, i.\"unique\", i.origin, i.partial,\n"
            "               i.columns, i.\"desc\", i.coll, ss.sql\n"
            "        FROM index_nosql AS i\n"
            "        LEFT JOIN information_schema.main_schema__demo AS ss\n"
            "        ON ss.name = i.name AND ss.type = 'index'\n"
            "        ORDER BY i.tbl_name, i.name\n"
            "    )\n"
            "SELECT * FROM indexes AS i ORDER BY i.tbl_name, i.name;",
        .viewTemplate     =
            "CREATE VIEW information_schema.indexes__demo AS\n"
            "SELECT * FROM infoschema_indexes;"
    },
    {
        .moduleName       = "infoschema_indexes_nosqlite",
        .tableDeclaration =
            "CREATE TABLE x(tbl_name TEXT, name TEXT, \"unique\" INTEGER, "
            "origin TEXT, partial INTEGER, columns TEXT, \"desc\" TEXT, coll TEXT, "
            "sql TEXT)",
        .selectSql        =
            "SELECT * FROM information_schema.indexes__demo AS i\n"
            "WHERE i.name NOT GLOB 'sqlite_*'\n"
            "ORDER BY i.tbl_name, i.name;",
        .viewTemplate     =
            "CREATE VIEW information_schema.indexes_nosqlite__demo AS\n"
            "SELECT * FROM infoschema_indexes_nosqlite;"
    },
    {
        .moduleName       = "infoschema_fkeys",
        .tableDeclaration =
            "CREATE TABLE x(src_table TEXT, src_cols TEXT, dst_table TEXT, "
            "dst_cols TEXT, on_update TEXT, on_delete TEXT, fk_id INTEGER)",
        .selectSql        =
            "SELECT t.tbl_name AS src_table, json_group_array(fk.\"from\" ORDER BY fk.seq) AS src_cols,\n"
            "       fk.\"table\" AS dst_table, json_group_array(fk.\"to\"   ORDER BY fk.seq) AS dst_cols,\n"
            "       fk.on_update, fk.on_delete, fk.id AS fk_id\n"
            "FROM information_schema.tables__demo AS t,\n"
            "     pragma_foreign_key_list(t.tbl_name, 'main') AS fk\n"
            "GROUP BY src_table, fk_id\n"
            "ORDER BY src_table, dst_table;",
        .viewTemplate     =
            "CREATE VIEW information_schema.fkeys__demo AS\n"
            "SELECT * FROM infoschema_fkeys;"
    },
    /*
    ** Compare the ordered JSON arrays up to the closing bracket of src_cols.
    ** This admits indexes with trailing terms. The LEFT JOIN also retains a
    ** foreign key with no candidate. Collation and partial predicates are
    ** available separately in the indexes inventory.
    */
    {
        .moduleName       = "infoschema_fkey_src_indexes",
        .tableDeclaration =
            "CREATE TABLE x(src_table TEXT, src_cols TEXT, candidate_index TEXT, "
            "index_columns TEXT)",
        .selectSql        =
            "SELECT\n"
            "    f.src_table, f.src_cols,\n"
            "    i.name AS candidate_index, i.columns AS index_columns\n"
            "FROM information_schema.fkeys__demo AS f\n"
            "LEFT JOIN information_schema.indexes__demo AS i\n"
            "ON f.src_table = i.tbl_name AND substr(f.src_cols, 1, length(f.src_cols) - 1) =\n"
            "                                substr(i.columns,  1, length(f.src_cols) - 1)\n"
            "ORDER BY f.src_table, i.name, f.src_cols;",
        .viewTemplate     =
            "CREATE VIEW information_schema.fkey_src_indexes__demo AS\n"
            "SELECT * FROM infoschema_fkey_src_indexes;"
    },
#if defined(SQLITE_ENABLE_ENVIRON) && SQLITE_ENABLE_ENVIRON != 0
    {
        .moduleName       = "infoschema_environ",
        .tableDeclaration = "CREATE TABLE x(name TEXT, value TEXT)",
        .nativeModule     = &environModule,
        .viewTemplate     =
            "CREATE VIEW information_schema.environ__demo AS\n"
            "SELECT * FROM infoschema_environ;"
    },
#endif
};
#define INVENTORY_COUNT ((int)(sizeof(inventories) / sizeof(inventories[0])))

#if defined(SQLITE_AUTOEXT_LIST)
/*
** The dispatcher supplies comma-terminated entries. Append the built-ins
** that SQLite initializes itself. json_each accepts the final comma.
*/
#ifdef SQLITE_ENABLE_FTS3
# define IS_AUTOEXT_FTS3 "\"fts3\","
#else
# define IS_AUTOEXT_FTS3 ""
#endif
#ifdef SQLITE_ENABLE_FTS5
# define IS_AUTOEXT_FTS5 "\"fts5\","
#else
# define IS_AUTOEXT_FTS5 ""
#endif
#ifdef SQLITE_ENABLE_ICU
# define IS_AUTOEXT_ICU "\"icu\","
#else
# define IS_AUTOEXT_ICU ""
#endif
#ifdef SQLITE_ENABLE_RTREE
# define IS_AUTOEXT_RTREE "\"rtree\","
#else
# define IS_AUTOEXT_RTREE ""
#endif
#ifdef SQLITE_ENABLE_DBPAGE_VTAB
# define IS_AUTOEXT_DBPAGE_VTAB "\"dbpage_vtab\","
#else
# define IS_AUTOEXT_DBPAGE_VTAB ""
#endif
#ifdef SQLITE_ENABLE_DBSTAT_VTAB
# define IS_AUTOEXT_DBSTAT_VTAB "\"dbstat_vtab\","
#else
# define IS_AUTOEXT_DBSTAT_VTAB ""
#endif
#ifdef SQLITE_ENABLE_STMTVTAB
# define IS_AUTOEXT_STMTVTAB "\"stmtvtab\","
#else
# define IS_AUTOEXT_STMTVTAB ""
#endif
#ifdef SQLITE_ENABLE_BYTECODE_VTAB
# define IS_AUTOEXT_BYTECODE_VTAB "\"bytecode_vtab\","
#else
# define IS_AUTOEXT_BYTECODE_VTAB ""
#endif

#define IS_AUTOEXT_JSON \
    "[" \
        SQLITE_AUTOEXT_LIST \
        IS_AUTOEXT_FTS3 \
        IS_AUTOEXT_FTS5 \
        IS_AUTOEXT_ICU \
        IS_AUTOEXT_RTREE \
        IS_AUTOEXT_DBPAGE_VTAB \
        IS_AUTOEXT_DBSTAT_VTAB \
        IS_AUTOEXT_STMTVTAB \
        IS_AUTOEXT_BYTECODE_VTAB \
    "]"

static const char autoextView[] =
    "CREATE VIEW information_schema.autoexts__demo AS\n"
    "SELECT DISTINCT value AS name\n"
    "FROM json_each('" IS_AUTOEXT_JSON "')\n"
    "ORDER BY name;";
#endif

#endif /* INFOSCHEMA_H */
/************** End of candidate infoschema.h ******************************************/
/* #include "infoschema.h" */


/*
** Connect the helper described by the static Inventory passed at registration.
** Mark it innocuous so stored views can use it with trusted_schema off.
** On success, return a table wrapper that xDisconnect will free.
*/
static int infoConnect(sqlite3 *db, void *aux, int argc, const char *const *argv,
                       sqlite3_vtab **out, char **pzErrMsg) {
    const Inventory *inventory = (const Inventory *)aux;
    InfoTable *table;
    int rc;

    (void)argc;
    (void)argv;
    (void)pzErrMsg;

    rc = sqlite3_vtab_config(db, SQLITE_VTAB_INNOCUOUS);
    if (rc == SQLITE_OK) {
        rc = sqlite3_declare_vtab(db, inventory->tableDeclaration);
    }
    if (rc != SQLITE_OK) {
        return rc;
    }
    table = sqlite3_malloc(sizeof(*table));
    if (!table) {
        return SQLITE_NOMEM;
    }
    memset(table, 0, sizeof(*table));
    table->db = db;
    table->inventory = inventory;
    *out = &table->base;
    return SQLITE_OK;
}


/*
** Offer a full scan for every inventory. SQLite evaluates outer constraints
** and supplies any ordering required by the caller.
*/
static int infoBestIndex(sqlite3_vtab *table, sqlite3_index_info *plan) {
    (void)table;
    (void)plan;
    return SQLITE_OK;
}


/*
** Release the table wrapper. Its descriptor has static storage and the
** connection is owned by SQLite.
*/
static int infoDisconnect(sqlite3_vtab *table) {
    sqlite3_free(table);
    return SQLITE_OK;
}


/*
** Allocate an empty cursor. xFilter prepares its statement when a scan starts.
*/
static int infoOpen(sqlite3_vtab *table, sqlite3_vtab_cursor **out) {
    InfoCursor *cursor = sqlite3_malloc(sizeof(*cursor));
    (void)table;

    if (!cursor) {
        return SQLITE_NOMEM;
    }
    memset(cursor, 0, sizeof(*cursor));
    *out = &cursor->base;
    return SQLITE_OK;
}


/*
** Finalize the cursor's statement even when the caller stopped fetching early.
*/
static int infoClose(sqlite3_vtab_cursor *base) {
    InfoCursor *cursor = (InfoCursor *)base;

    sqlite3_finalize(cursor->rows);
    sqlite3_free(cursor);
    return SQLITE_OK;
}


/*
** Copy the connection diagnostic into the virtual table's SQLite-owned
** error slot and propagate the original prepare or step result code.
*/
static int scanError(InfoTable *table, int rc) {
    sqlite3_free(table->base.zErrMsg);
    table->base.zErrMsg = sqlite3_mprintf("%s", sqlite3_errmsg(table->db));
    return rc;
}


/*
** Step once. A row gets the next scan-local rowid. End of input sets EOF
** and returns SQLITE_OK; a step error also sets EOF and reports its cause.
*/
static int infoNext(sqlite3_vtab_cursor *base) {
    InfoCursor *cursor = (InfoCursor *)base;
    int rc = sqlite3_step(cursor->rows);

    cursor->eof = (rc != SQLITE_ROW);
    switch (rc) {
    case SQLITE_ROW:
        ++cursor->rowid;
        return SQLITE_OK;
    case SQLITE_DONE:
        return SQLITE_OK;
    default:
        return scanError((InfoTable *)base->pVtab, rc);
    }
}


/*
** Render validated names into a sqlite3_free()-owned copy, or return NULL
** on allocation failure. Left-pad the schema and right-pad the suffix with
** spaces to preserve slot widths and keep the suffix adjacent to its view
** name. Match the dot and space delimiting the slots in the original SQL
** so a module name inside the JSON array cannot be mistaken for a slot.
*/
static char *renderSql(const char *source, const char *schema, const char *suffix) {
    char *sql = sqlite3_mprintf("%s", source);
    size_t schemaLength = strlen(schema);
    size_t schemaPadding = IS_SCHEMA_WIDTH - schemaLength;
    size_t suffixLength = strlen(suffix);
    size_t offset = 0;

    if (!sql) {
        return NULL;
    }

    while (source[offset]) {
        const char *input = source + offset;
        char *output = sql + offset;

        if (strncmp(input, IS_SCHEMA ".", IS_SCHEMA_WIDTH + 1) == 0) {
            memset(output, ' ', schemaPadding);
            memcpy(output + schemaPadding, schema, schemaLength);
            offset += IS_SCHEMA_WIDTH;
        } else if (strncmp(input, IS_SUFFIX " ", IS_SUFFIX_WIDTH + 1) == 0) {
            memcpy(output, suffix, suffixLength);
            memset(output + suffixLength, ' ', IS_SUFFIX_WIDTH - suffixLength);
            offset += IS_SUFFIX_WIDTH;
        } else {
            ++offset;
        }
    }
    return sql;
}


/*
** Prepare the cursor's SELECT on the caller's connection. A SELECT that
** references another public view must use the active attachment and suffix.
** Prepare self-contained queries verbatim. On success the caller owns *rows.
*/
static int prepareInventory(InfoTable *table, sqlite3_stmt **rows) {
    const char *sql = table->inventory->selectSql;
    char *rendered;
    const Activation *state;
    int rc;

    if (!strstr(sql, IS_SCHEMA ".")) {
        return sqlite3_prepare_v2(table->db, sql, -1, rows, NULL);
    }

    state = sqlite3_get_clientdata(table->db, IS_ACTIVATION_KEY);
    rendered = renderSql(sql, state->activeSchema, state->activeSuffix);
    if (!rendered) {
        return SQLITE_NOMEM;
    }
    rc = sqlite3_prepare_v2(table->db, rendered, -1, rows, NULL);
    sqlite3_free(rendered);
    return rc;
}


/*
** Start or rewind a full scan. Discard any previous statement and position
** the new one on the first row (or EOF) before SQLite calls xColumn.
*/
static int infoFilter(sqlite3_vtab_cursor *base, int idx, const char *name,
                      int argc, sqlite3_value **argv) {
    InfoCursor *cursor = (InfoCursor *)base;
    InfoTable *table = (InfoTable *)base->pVtab;
    int rc;

    (void)idx;
    (void)name;
    (void)argc;
    (void)argv;

    sqlite3_finalize(cursor->rows);
    cursor->rows = NULL;
    cursor->rowid = 0;
    rc = prepareInventory(table, &cursor->rows);
    if (rc != SQLITE_OK) {
        return scanError(table, rc);
    }
    return infoNext(base);
}


/*
** Report the position established by xFilter or xNext without stepping.
*/
static int infoEof(sqlite3_vtab_cursor *base) {
    return ((InfoCursor *)base)->eof;
}


/*
** Forward the current SELECT value at the declared column index, preserving
** its SQLite storage class, including NULL.
*/
static int infoColumn(sqlite3_vtab_cursor *base, sqlite3_context *ctx, int column) {
    InfoCursor *cursor = (InfoCursor *)base;
    sqlite3_value *value = sqlite3_column_value(cursor->rows, column);

    sqlite3_result_value(ctx, value);
    return SQLITE_OK;
}


/*
** Return the current row's one-based position within this scan. A fresh
** scan numbers its rows again.
*/
static int infoRowid(sqlite3_vtab_cursor *base, sqlite3_int64 *rowid) {
    *rowid = ((InfoCursor *)base)->rowid;
    return SQLITE_OK;
}


#if defined(SQLITE_ENABLE_ENVIRON) && SQLITE_ENABLE_ENVIRON != 0
/*
** Capture the current environment at xFilter, independently of activation.
** Return a double-NUL-terminated block owned by the caller on success.
*/


#ifdef _WIN32


static int captureEnvironment(char **out) {
    wchar_t *block = GetEnvironmentStringsW();
    const wchar_t *end = block;
    int length;
    int bytes;
    char *copy = NULL;
    int rc = SQLITE_OK;

    if (!block) {
        return SQLITE_ERROR;
    }
    while (*end) {
        end += wcslen(end) + 1;
    }

    /* Include the empty record that terminates the block. */
    if (end - block >= INT_MAX) {
        FreeEnvironmentStringsW(block);
        return SQLITE_TOOBIG;
    }
    length = (int)(end - block) + 1;
    bytes = WideCharToMultiByte(CP_UTF8, 0, block, length, NULL, 0, NULL, NULL);
    if (!bytes) {
        rc = SQLITE_ERROR;
    } else {
        copy = sqlite3_malloc(bytes);
        if (!copy) {
            rc = SQLITE_NOMEM;
        } else if (!WideCharToMultiByte(CP_UTF8, 0, block, length, copy, bytes, NULL, NULL)) {
            sqlite3_free(copy);
            rc = SQLITE_ERROR;
        }
    }

    FreeEnvironmentStringsW(block);
    if (rc == SQLITE_OK) {
        *out = copy;
    }
    return rc;
}


#else


/*
** POSIX exposes a borrowed vector. The host must serialize changes with
** this copy. After capture, changes cannot invalidate the cursor's rows.
*/
static int captureEnvironment(char **out) {
#ifdef __APPLE__
    char **vars = *_NSGetEnviron();
#else
    char **vars = environ;
#endif
    sqlite3_str *block = sqlite3_str_new(NULL);
    int rc;

    while (vars && *vars) {
        if (**vars) {
            sqlite3_str_appendall(block, *vars);
            sqlite3_str_appendchar(block, 1, '\0');
        }
        ++vars;
    }
    sqlite3_str_appendchar(block, 1, '\0');

    rc = sqlite3_str_errcode(block);
    *out = sqlite3_str_finish(block);
    return rc;
}


#endif /* _WIN32 */


/*
** Return the byte length of a valid non-ASCII UTF-8 character, or zero
** for malformed input. POSIX environment strings can contain arbitrary
** bytes. A split value must still be valid JSON text.
*/
static int environUtf8Width(const unsigned char *s, size_t available) {
    int width;
    int i;

    if (s[0] < 0xc2 || s[0] > 0xf4) {
        return 0;
    }
    width = s[0] < 0xe0 ? 2 : (s[0] < 0xf0 ? 3 : 4);
    if (available < (size_t)width) {
        return 0;
    }
    for (i = 1; i < width; ++i) {
        if ((s[i] & 0xc0) != 0x80) {
            return 0;
        }
    }

    /* Reject overlong encodings, surrogates and values above U+10FFFF. */
    if ((s[0] == 0xe0 && s[1] < 0xa0) || (s[0] == 0xed && s[1] >= 0xa0) ||
        (s[0] == 0xf0 && s[1] < 0x90) || (s[0] == 0xf4 && s[1] >= 0x90)) {
        return 0;
    }
    return width;
}


/*
** Append one JSON string. A backslash before a quote already escapes it.
** Encode other backslashes literally so Windows paths survive JSON decoding.
*/
static void appendEnvironString(sqlite3_str *json, const char *p, const char *end) {
    sqlite3_str_appendchar(json, 1, '"');
    while (p < end) {
        unsigned char c = (unsigned char)*p;

        if (c == '\\' && p + 1 < end && p[1] == '"') {
            ++p;
            c = '"';
        }
        if (c == '"' || c == '\\') {
            sqlite3_str_appendchar(json, 1, '\\');
            sqlite3_str_appendchar(json, 1, (char)c);
        } else if (c < 0x20) {
            sqlite3_str_appendf(json, "\\u%04x", (unsigned)c);
        } else if (c < 0x80) {
            sqlite3_str_appendchar(json, 1, (char)c);
        } else {
            int width = environUtf8Width((const unsigned char *)p, (size_t)(end - p));

            if (width) {
                sqlite3_str_append(json, p, width);
                p += width - 1;
            } else {
                sqlite3_str_appendall(json, "\\ufffd");
            }
        }
        ++p;
    }
    sqlite3_str_appendchar(json, 1, '"');
}


/*
** Skip blank fields. Trim spaces only to recognize a pair of outer quotes.
** Spaces within that pair or in an unquoted path belong to the path.
*/
static void appendEnvironField(sqlite3_str *json, const char *start, const char *end) {
    const char *left = start;
    const char *right = end;

    while (left < right && *left == ' ') {
        ++left;
    }
    if (left == right) {
        return;
    }
    while (right[-1] == ' ') {
        --right;
    }
    if (right - left >= 2 && *left == '"' && right[-1] == '"') {
        start = left + 1;
        end = right - 1;
        left = start;
        while (left < end && *left == ' ') {
            ++left;
        }
        if (left == end) {
            return;
        }
    }

    if (sqlite3_str_length(json) > 1) {
        sqlite3_str_appendchar(json, 1, ',');
    }
    appendEnvironString(json, start, end);
}


/*
** Preserve scalars verbatim. A single separator selects array formatting
** even when no fields survive. Give SQLite ownership of the finished text.
*/
static int resultEnvironValue(sqlite3_context *ctx, const char *value) {
    const char *sep = strchr(value, PATH_LIST_SEP);
    sqlite3_str *json;
    char *text;
    int rc;

    if (!sep) {
        sqlite3_result_text(ctx, value, -1, SQLITE_TRANSIENT);
        return SQLITE_OK;
    }

    json = sqlite3_str_new(sqlite3_context_db_handle(ctx));
    sqlite3_str_appendchar(json, 1, '[');
    do {
        appendEnvironField(json, value, sep);
        value = sep + 1;
        sep = strchr(value, PATH_LIST_SEP);
    } while (sep);
    appendEnvironField(json, value, value + strlen(value));
    sqlite3_str_appendchar(json, 1, ']');

    rc = sqlite3_str_errcode(json);
    text = sqlite3_str_finish(json);
    if (rc != SQLITE_OK) {
        sqlite3_free(text);
        return rc;
    }
    sqlite3_result_text(ctx, text, -1, sqlite3_free);
    return SQLITE_OK;
}


/*
** Allocate a cursor with no snapshot until SQLite starts a scan.
*/
static int environOpen(sqlite3_vtab *table, sqlite3_vtab_cursor **out) {
    EnvironCursor *cursor = sqlite3_malloc(sizeof(*cursor));

    (void)table;
    if (!cursor) {
        return SQLITE_NOMEM;
    }
    memset(cursor, 0, sizeof(*cursor));
    *out = &cursor->base;
    return SQLITE_OK;
}


/*
** Release both allocations, including on early exit from a scan.
*/
static int environClose(sqlite3_vtab_cursor *base) {
    EnvironCursor *cursor = (EnvironCursor *)base;

    sqlite3_free(cursor->snapshot);
    sqlite3_free(cursor);
    return SQLITE_OK;
}


/*
** Find a named record or the final empty string. A Windows drive entry
** such as =C:=C:\work uses the second equals sign as its delimiter.
*/
static void positionEnviron(EnvironCursor *cursor) {
    cursor->delimiter = NULL;
    while (*cursor->entry) {
        const char *start = cursor->entry;
#ifdef _WIN32
        if (*start == '=') {
            ++start;
        }
#endif
        cursor->delimiter = strchr(start, '=');
        if (cursor->delimiter && cursor->delimiter != start) {
            ++cursor->rowid;
            return;
        }
        cursor->delimiter = NULL;
        cursor->entry += strlen(cursor->entry) + 1;
    }
}


/*
** Replace a previous scan, including when SQLite reuses a cursor in a join.
*/
static int environFilter(sqlite3_vtab_cursor *base, int idx, const char *name,
                         int argc, sqlite3_value **argv) {
    EnvironCursor *cursor = (EnvironCursor *)base;
    int rc;

    (void)idx;
    (void)name;
    (void)argc;
    (void)argv;

    sqlite3_free(cursor->snapshot);
    cursor->snapshot = NULL;
    cursor->delimiter = NULL;
    cursor->rowid = 0;
    rc = captureEnvironment(&cursor->snapshot);
    if (rc == SQLITE_OK) {
        cursor->entry = cursor->snapshot;
        positionEnviron(cursor);
    }
    return rc;
}


/*
** Walk past the current record's terminator and seek the next named row.
*/
static int environNext(sqlite3_vtab_cursor *base) {
    EnvironCursor *cursor = (EnvironCursor *)base;

    cursor->entry += strlen(cursor->entry) + 1;
    positionEnviron(cursor);
    return SQLITE_OK;
}


/*
** A missing delimiter marks the end of the snapshot.
*/
static int environEof(sqlite3_vtab_cursor *base) {
    return ((EnvironCursor *)base)->delimiter == NULL;
}


/*
** Return the name up to the delimiter or format only the requested value.
*/
static int environColumn(sqlite3_vtab_cursor *base, sqlite3_context *ctx, int column) {
    EnvironCursor *cursor = (EnvironCursor *)base;

    if (column == 0) {
        int length = (int)(cursor->delimiter - cursor->entry);

        sqlite3_result_text(ctx, cursor->entry, length, SQLITE_TRANSIENT);
        return SQLITE_OK;
    }
    return resultEnvironValue(ctx, cursor->delimiter + 1);
}


/*
** Report the one-based position in this cursor's snapshot.
*/
static int environRowid(sqlite3_vtab_cursor *base, sqlite3_int64 *rowid) {
    *rowid = ((EnvironCursor *)base)->rowid;
    return SQLITE_OK;
}


#ifdef _WIN32
/*
** Convert an exact UTF-16 filename to UTF-8 even in SQLITE_OMIT_UTF16 builds.
** Give SQLite the converted buffer only after the complete conversion succeeds.
*/
static void resultPathUtf8(sqlite3_context *ctx, const wchar_t *path, int length) {
    int bytes = WideCharToMultiByte(CP_UTF8, WC_ERR_INVALID_CHARS, path, length,
                                    NULL, 0, NULL, NULL);
    char *text;

    if (!bytes) {
        sqlite3_result_null(ctx);
        return;
    }
    text = sqlite3_malloc(bytes);
    if (!text) {
        sqlite3_result_error_nomem(ctx);
        return;
    }

    if (WideCharToMultiByte(CP_UTF8, WC_ERR_INVALID_CHARS, path, length,
                            text, bytes, NULL, NULL) != bytes) {
        sqlite3_free(text);
        sqlite3_result_null(ctx);
        return;
    }
    sqlite3_result_text(ctx, text, bytes, sqlite3_free);
}


/*
** Borrow the module handle for the given address. GetModuleFileNameW
** returns the capacity on truncation. Never publish a partial filename.
*/
static void resultWindowsPath(sqlite3_context *ctx, const void *address) {
    const DWORD flags = GET_MODULE_HANDLE_EX_FLAG_FROM_ADDRESS |
                        GET_MODULE_HANDLE_EX_FLAG_UNCHANGED_REFCOUNT;
    const DWORD capacity = 32768;
    HMODULE module = NULL;
    wchar_t *path;
    DWORD length;

    if (!GetModuleHandleExW(flags, (LPCWSTR)address, &module)) {
        sqlite3_result_null(ctx);
        return;
    }

    path = sqlite3_malloc64(capacity * sizeof(*path));
    if (!path) {
        sqlite3_result_error_nomem(ctx);
        return;
    }

    length = GetModuleFileNameW(module, path, capacity);
    if (length == 0 || length >= capacity) {
        sqlite3_result_null(ctx);
    } else {
        resultPathUtf8(ctx, path, (int)length);
    }
    sqlite3_free(path);
}
#endif


/*
** Return the loader's spelling of the engine path, including relative paths.
** The address belongs to this registration even if a different SQLite image
** subsequently initializes the same extension. Missing metadata yields NULL.
*/
static void sqlitePathSql(sqlite3_context *ctx, int argc, sqlite3_value **argv) {
    const void *address = sqlite3_user_data(ctx);
#ifdef IS_HAVE_DLADDR
    Dl_info image;
#endif

    (void)argc;
    (void)argv;

#ifdef _WIN32
    resultWindowsPath(ctx, address);
#elif defined(IS_HAVE_DLADDR)
    if (dladdr(address, &image) && image.dli_fname && *image.dli_fname) {
        sqlite3_result_text(ctx, image.dli_fname, -1, SQLITE_TRANSIENT);
    } else {
        sqlite3_result_null(ctx);
    }
#else
    (void)address;
    sqlite3_result_null(ctx);
#endif
}


#endif /* SQLITE_ENABLE_ENVIRON */


/*
** Validate a byte-counted, unquoted identifier fragment before SQL rendering.
** Both kinds allow ASCII letters, digits and underscore within their slot.
** A schema must start with a letter or underscore and pass the keyword check.
** On success *name borrows text, or points to the static default for zero length.
*/
static int validateName(const char *text, size_t length, NameKind kind, const char **name) {
    const int isSchema = (kind == SCHEMA_NAME);
    size_t maxLength = isSchema ? IS_SCHEMA_WIDTH : IS_SUFFIX_WIDTH;
    size_t i;

    *name = isSchema ? IS_SCHEMA : "";
    if (!length) {
        return SQLITE_OK;
    }
    if (length > maxLength) {
        return SQLITE_ERROR;
    }
    for (i = 0; i < length; ++i) {
        int c = text[i];
        int isLetter = (c >= 'A' && c <= 'Z') || (c >= 'a' && c <= 'z');
        int digitAllowed = !isSchema || i > 0;
        int isDigit = c >= '0' && c <= '9';

        if (c != '_' && !isLetter && !(isDigit && digitAllowed)) {
            return SQLITE_ERROR;
        }
    }
    if (isSchema && sqlite3_keyword_check(text, (int)length)) {
        return SQLITE_ERROR;
    }
    *name = text;
    return SQLITE_OK;
}


/*
** Decode one isa() argument. Missing, NULL and empty TEXT use the default.
** Validate the full UTF-8 byte count so an embedded NUL is rejected too.
** A nondefault result borrows SQLite's argument text for this call.
*/
static int readName(sqlite3_value *arg, NameKind kind, const char **name) {
    const unsigned char *text;

    if (!arg || sqlite3_value_type(arg) == SQLITE_NULL) {
        return validateName(NULL, 0, kind, name);
    }
    if (sqlite3_value_type(arg) != SQLITE_TEXT) {
        return SQLITE_ERROR;
    }
    text = sqlite3_value_text(arg);
    if (!text) {
        return SQLITE_NOMEM;
    }
    return validateName((const char *)text, (size_t)sqlite3_value_bytes(arg), kind, name);
}


/* Render one public view and release its SQL even if creation fails. */
static int createView(sqlite3 *db, const char *viewTemplate, const char *schema,
                      const char *suffix, char **pzErrMsg) {
    char *sql = renderSql(viewTemplate, schema, suffix);
    int rc;

    if (!sql) {
        return SQLITE_NOMEM;
    }
    rc = sqlite3_exec(db, sql, NULL, NULL, pzErrMsg);
    sqlite3_free(sql);
    return rc;
}


/*
** Create the public view definitions in the newly attached schema. SQLite
** resolves their helper names when the views are used, so registration can
** follow this step. On the first failure the caller cleans up the attachment.
*/
static int createInventoryViews(sqlite3 *db, const char *schema, const char *suffix,
                                char **pzErrMsg) {
    int i;

    for (i = 0; i < INVENTORY_COUNT; ++i) {
        int rc = createView(db, inventories[i].viewTemplate, schema, suffix, pzErrMsg);

        if (rc != SQLITE_OK) {
            return rc;
        }
    }
#if defined(SQLITE_AUTOEXT_LIST)
    return createView(db, autoextView, schema, suffix, pzErrMsg);
#else
    return SQLITE_OK;
#endif
}


/*
** Install each helper once per connection, using its static descriptor as
** module data. Registrations survive DETACH. After a partial failure the
** count identifies the first module a later activation must retry.
*/
static int registerInventoryModules(sqlite3 *db, Activation *state) {
    while (state->registeredModules < INVENTORY_COUNT) {
        const Inventory *item = &inventories[state->registeredModules];
        const sqlite3_module *module = &infoModule;
        int rc;

#if defined(SQLITE_ENABLE_ENVIRON) && SQLITE_ENABLE_ENVIRON != 0
        if (item->nativeModule) {
            module = item->nativeModule;
        }
#endif
        rc = sqlite3_create_module(db, item->moduleName, module, (void *)item);

        if (rc != SQLITE_OK) {
            return rc;
        }
        ++state->registeredModules;
    }
    return SQLITE_OK;
}


/*
** Try to remove an attachment created by this activation. If DETACH also
** fails and diagnostics were requested, combine both causes in *pzErrMsg.
** The caller still returns the original activation result code.
*/
static void detachAfterFailure(sqlite3 *db, const char *schema, int activationRc,
                               char **pzErrMsg) {
    char detach[sizeof("DETACH ") + IS_SCHEMA_WIDTH];
    char *cleanupError = NULL;
    int rc;

    sqlite3_snprintf(sizeof(detach), detach, "DETACH %s", schema);
    rc = sqlite3_exec(db, detach, NULL, NULL, &cleanupError);
    if (rc != SQLITE_OK && pzErrMsg) {
        const char *cause = *pzErrMsg ? *pzErrMsg : sqlite3_errstr(activationRc);
        const char *cleanup = cleanupError ? cleanupError : sqlite3_errstr(rc);
        char *detail = sqlite3_mprintf("%s; could not detach %s: %s", cause, schema, cleanup);

        sqlite3_free(*pzErrMsg);
        *pzErrMsg = detail;
    }
    sqlite3_free(cleanupError);
}


/*
** Attach private in-memory storage under a validated name. The amalgamation
** temporarily enables URI parsing for the memory URI, including on client
** probe connections, and restores the original open flags after ATTACH.
** The public-API build uses the ordinary :memory: filename.
*/
static int attachInformationSchema(sqlite3 *db, const char *schema, char **pzErrMsg) {
    char attach[sizeof(IS_ATTACH_SQL) + IS_SCHEMA_WIDTH];
#if defined(SQLITE_CORE) && defined(SQLITE_AMALGAMATION)
    unsigned int savedFlags = db->openFlags;
    int rc;
#endif

    sqlite3_snprintf(sizeof(attach), attach, IS_ATTACH_SQL "%s", schema);
#if defined(SQLITE_CORE) && defined(SQLITE_AMALGAMATION)
    db->openFlags = savedFlags | SQLITE_OPEN_URI;
    rc = sqlite3_exec(db, attach, NULL, NULL, pzErrMsg);
    db->openFlags = savedFlags;
    return rc;
#else
    return sqlite3_exec(db, attach, NULL, NULL, pzErrMsg);
#endif
}


#if defined(SQLITE_CORE) && defined(SQLITE_AMALGAMATION)
/*
** ATTACH survives a caller rollback. Commit the new attachment's B-tree so
** its view definitions survive with it. Roll back that B-tree on error.
** The caller's work in main and its savepoints remain under caller control.
*/
static int finishAttachedSchema(sqlite3 *db, const char *schema, int rc) {
    int index = sqlite3FindDbName(db, schema);
    Btree *tree;

    if (index < 2) {
        return rc == SQLITE_OK ? SQLITE_ERROR : rc;
    }
    tree = db->aDb[index].pBt;
    if (rc == SQLITE_OK) {
        rc = sqlite3BtreeCommit(tree);
    }
    if (rc != SQLITE_OK) {
        sqlite3BtreeRollback(tree, SQLITE_ABORT_ROLLBACK, 0);
    }
    return rc;
}
#endif


/*
** Perform a fresh activation with validated names. Only a successful ATTACH
** gives this call a schema to clean up. Create its views, register helpers,
** then record both names after success. The public-API path needs autocommit;
** the amalgamation can finish the new B-tree inside a caller transaction.
*/
static int infoschemaInitActivate(sqlite3 *db, Activation *state, const char *schema,
                                  const char *suffix, char **pzErrMsg) {
    int rc;

#if !defined(SQLITE_CORE) || !defined(SQLITE_AMALGAMATION)
    /* The public API cannot commit a single attached database. */
    if (!sqlite3_get_autocommit(db)) {
        if (pzErrMsg) {
            *pzErrMsg = sqlite3_mprintf("fresh information schema activation requires autocommit");
        }
        return SQLITE_ERROR;
    }
#endif

    rc = attachInformationSchema(db, schema, pzErrMsg);
    if (rc != SQLITE_OK) {
        return rc;
    }

    rc = createInventoryViews(db, schema, suffix, pzErrMsg);
    if (rc == SQLITE_OK) {
        rc = registerInventoryModules(db, state);
    }
#if defined(SQLITE_CORE) && defined(SQLITE_AMALGAMATION)
    if (!sqlite3_get_autocommit(db)) {
        rc = finishAttachedSchema(db, schema, rc);
    }
#endif
    if (rc != SQLITE_OK) {
        detachAfterFailure(db, schema, rc, pzErrMsg);
        return rc;
    }

    memcpy(state->activeSchema, schema, strlen(schema) + 1);
    memcpy(state->activeSuffix, suffix, strlen(suffix) + 1);
    return SQLITE_OK;
}


/*
** Implement the direct-only SQL function isa([schema [, suffix]]).
** Check arity first. If the remembered name is attached, return SQL NULL
** without inspecting argument values. Otherwise resolve each name afresh
** from the arguments and defaults, independent of startup environment values.
** Successful activation also leaves the SQL result NULL.
*/
static void activateSql(sqlite3_context *ctx, int argc, sqlite3_value **argv) {
    sqlite3 *db = sqlite3_context_db_handle(ctx);
    Activation *state = sqlite3_user_data(ctx);
    const char *schema = IS_SCHEMA;
    const char *suffix = "";
    char *zErrMsg = NULL;
    int rc;

    if (argc > 2) {
        sqlite3_result_error(ctx, "isa accepts up to two arguments", -1);
        return;
    }
    if (state->activeSchema[0] && sqlite3_db_readonly(db, state->activeSchema) >= 0) {
        return;
    }
    rc = readName(argc > 0 ? argv[0] : NULL, SCHEMA_NAME, &schema);
    if (rc == SQLITE_OK) {
        rc = readName(argc > 1 ? argv[1] : NULL, VIEW_SUFFIX, &suffix);
    }
    if (rc == SQLITE_ERROR) {
        sqlite3_result_error(ctx, "invalid information schema name or view suffix", -1);
        return;
    }
    if (rc == SQLITE_OK) {
        rc = infoschemaInitActivate(db, state, schema, suffix, &zErrMsg);
    }
    if (rc != SQLITE_OK) {
        sqlite3_result_error(ctx, zErrMsg ? zErrMsg : sqlite3_errstr(rc), -1);
        sqlite3_result_error_code(ctx, rc);
    }
    sqlite3_free(zErrMsg);
}


#ifndef SQLITE_OMIT_INFOSCHEMA_AUTOACTIVATE
/*
** Return true when the runtime omission switch contains a nonempty value
** other than the single character '0'. The build-time guard above removes
** the startup path entirely when the macro is defined.
*/
static int omitAutoactivate(void) {
#ifdef _WIN32
    wchar_t value[2] = {0};
    DWORD length = GetEnvironmentVariableW(L"SQLITE_OMIT_INFOSCHEMA_AUTOACTIVATE", value, 2);

    /* A longer value exceeds the buffer and always suppresses activation. */
    return length > 1 || (length == 1 && value[0] != L'0');
#else
    const char *value = getenv("SQLITE_OMIT_INFOSCHEMA_AUTOACTIVATE");

    return value && *value && strcmp(value, "0") != 0;
#endif /* _WIN32 */
}


/*
** Resolve one startup setting independently using the same identifier rules
** as isa(). Copy the validated name, including its terminator, into out;
** the caller provides a buffer the size of the corresponding template slot
** plus one. On Windows, validate the wide environment value before copying.
*/
static int readStartupName(NameKind kind, char *out) {
    const char *name;
    int rc;
#ifdef _WIN32
    const wchar_t *key = kind == SCHEMA_NAME ? L"SQLITE_INFOSCHEMA_NAME" : L"SQLITE_INFOSCHEMA_SUFFIX";
    wchar_t wide[sizeof(IS_SCHEMA)];
    char text[sizeof(IS_SCHEMA)];
    DWORD length;
    DWORD i;

    SetLastError(ERROR_SUCCESS);
    length = GetEnvironmentVariableW(key, wide, sizeof(wide) / sizeof(wide[0]));
    if (!length) {
        DWORD error = GetLastError();
        if (error != ERROR_SUCCESS && error != ERROR_ENVVAR_NOT_FOUND) {
            return SQLITE_ERROR;
        }
    }
    if (length >= sizeof(text)) {
        return SQLITE_ERROR;
    }
    for (i = 0; i < length; ++i) {
        if (wide[i] > 127) {
            return SQLITE_ERROR;
        }
        text[i] = (char)wide[i];
    }
    text[length] = '\0';
    rc = validateName(text, length, kind, &name);
#else
    const char *key = kind == SCHEMA_NAME ? "SQLITE_INFOSCHEMA_NAME" : "SQLITE_INFOSCHEMA_SUFFIX";
    const char *text = getenv(key);

    rc = validateName(text, text ? strlen(text) : 0, kind, &name);
#endif
    if (rc == SQLITE_OK) {
        memcpy(out, name, strlen(name) + 1);
    }
    return rc;
}


/*
** Read both startup names before attempting ATTACH. An invalid setting
** fails initialization before any new schema is attached.
*/
static int autoactivate(sqlite3 *db, Activation *state, char **pzErrMsg) {
    char schema[sizeof(IS_SCHEMA)];
    char suffix[sizeof(IS_SUFFIX)];
    int rc = readStartupName(SCHEMA_NAME, schema);

    if (rc == SQLITE_OK) {
        rc = readStartupName(VIEW_SUFFIX, suffix);
    }
    if (rc != SQLITE_OK) {
        if (pzErrMsg) {
            *pzErrMsg = sqlite3_mprintf("invalid information schema name or view suffix");
        }
        return rc;
    }
    return infoschemaInitActivate(db, state, schema, suffix, pzErrMsg);
}
#endif  /* SQLITE_OMIT_INFOSCHEMA_AUTOACTIVATE */


/*
** Initialize one SQLite connection. Client data owns the activation record;
** isa() borrows it. An existing record makes repeated initialization a no-op.
** Install the scalar functions independently of optional startup activation.
** The path scalar borrows an address that lives as long as the SQLite image.
** On failure after client data installation, unwind the attachment and module
** registrations as applicable, then clear the record.
*/
static int infoschemaInit(sqlite3 *db, char **pzErrMsg) {
    Activation *state;
    int rc;
#if defined(SQLITE_ENABLE_ENVIRON) && SQLITE_ENABLE_ENVIRON != 0
# ifdef SQLITE_CORE
    const void *image = &sqlitePathAnchor;
# else
    /* SQLITE_EXTENSION_INIT2 just installed this connection's pApi. */
    const void *image = sqlite3_api;
# endif
#endif

    if (sqlite3_libversion_number() < 3044000) {
        if (pzErrMsg) {
            *pzErrMsg = sqlite3_mprintf("Info Schema requires SQLite 3.44 or later");
        }
        return SQLITE_ERROR;
    }
    if (sqlite3_get_clientdata(db, IS_ACTIVATION_KEY)) {
        return SQLITE_OK;
    }

    state = sqlite3_malloc(sizeof(*state));
    if (!state) {
        return SQLITE_NOMEM;
    }
    memset(state, 0, sizeof(*state));
    rc = sqlite3_set_clientdata(db, IS_ACTIVATION_KEY, state, sqlite3_free);
    if (rc != SQLITE_OK) {
        return rc;
    }
#ifndef SQLITE_OMIT_INFOSCHEMA_AUTOACTIVATE
    if (!omitAutoactivate()) {
        rc = autoactivate(db, state, pzErrMsg);
    }
#endif

#if defined(SQLITE_ENABLE_ENVIRON) && SQLITE_ENABLE_ENVIRON != 0
    if (rc == SQLITE_OK) {
        rc = sqlite3_create_function_v2(db, sqlitePathName, 0, SQLITE_UTF8 | SQLITE_INNOCUOUS,
                                        (void *)image, sqlitePathSql, NULL, NULL, NULL);
    }
#endif
    if (rc == SQLITE_OK) {
        rc = sqlite3_create_function_v2(db, "isa", -1, SQLITE_UTF8 | SQLITE_DIRECTONLY,
                                        state, activateSql, NULL, NULL, NULL);
#if defined(SQLITE_ENABLE_ENVIRON) && SQLITE_ENABLE_ENVIRON != 0
        if (rc != SQLITE_OK) {
            sqlite3_create_function_v2(db, sqlitePathName, 0, SQLITE_UTF8,
                                       NULL, NULL, NULL, NULL, NULL);
        }
#endif
    }
    if (rc == SQLITE_OK) {
        return SQLITE_OK;
    }

    if (state->activeSchema[0]) {
        detachAfterFailure(db, state->activeSchema, rc, pzErrMsg);
    }
    while (state->registeredModules > 0) {
        --state->registeredModules;
        sqlite3_create_module(db, inventories[state->registeredModules].moduleName, NULL, NULL);
    }
    sqlite3_set_clientdata(db, IS_ACTIVATION_KEY, NULL, NULL);
    return rc;
}


#ifdef SQLITE_CORE


/*
** Entry point for the bundled dispatcher. Return the connection initializer's
** SQLite result code; the dispatcher supplies no diagnostic output slot.
*/
int sqlite3InfoschemaInit(sqlite3 *db) {
    return infoschemaInit(db, NULL);
}


#else


/*
** Loadable-extension entry point. Install the host SQLite API table before
** initialization. On failure, return the SQLite result code and pass any
** allocated diagnostic to the loader through its error slot.
*/
# ifdef _WIN32
__declspec(dllexport)
# endif
int sqlite3_infoschema_init(
    sqlite3 *db,
    char **pzErrMsg,
    const sqlite3_api_routines *pApi
) {
    SQLITE_EXTENSION_INIT2(pApi);
    return infoschemaInit(db, pzErrMsg);
}


#endif /* SQLITE_CORE */
