/*
** Read-only, eponymous virtual tables for SQLite's reflection queries.
*/
#ifndef SQLITE_CORE
# include "sqlite3ext.h"
  SQLITE_EXTENSION_INIT1
#else
# include "sqlite3.h"
#endif
#include <string.h>

typedef struct {
    const char *zName;
    const char *zDecl;
    const char *zSql;
} InfoschemaDef;

typedef struct {
    sqlite3_vtab base;
    sqlite3 *db;
    const InfoschemaDef *def;
} InfoschemaVtab;

typedef struct {
    sqlite3_vtab_cursor base;
    sqlite3_stmt *stmt;
    sqlite3_int64 rowid;
    int eof;
} InfoschemaCursor;

#define INFOSCHEMA_TABLES "type='table' AND name NOT GLOB 'sqlite_*'"

#define INFOSCHEMA_VIEWS "type='view'"

#define INFOSCHEMA_INDEXES "type='index'"

#define INFOSCHEMA_TRIGGERS "type='trigger'"

static const InfoschemaDef infoschemaDefs[] = {
    {"main_sqlite_schema", "CREATE TABLE x(rowid INTEGER,type TEXT,name TEXT,tbl_name TEXT,sql TEXT)",
     "SELECT rowid, type, name, tbl_name, sql FROM main.sqlite_schema "
     "WHERE name NOT GLOB 'sqlite_*' ORDER BY type, tbl_name, name"},
    {"is_funcs", "CREATE TABLE x(name,builtin,type,enc,narg,flags)",
     "SELECT name,builtin,type,enc,narg,flags FROM pragma_function_list "
     "ORDER BY builtin,name,narg"},
    {"is_databases", "CREATE TABLE x(seq,name,file)",
     "SELECT seq,name,file FROM pragma_database_list"},
    {"is_colls", "CREATE TABLE x(seq,name)",
     "SELECT seq,name FROM pragma_collation_list ORDER BY seq"},
    {"is_pragmas", "CREATE TABLE x(name)",
     "SELECT name FROM pragma_pragma_list ORDER BY name"},
    {"is_mods", "CREATE TABLE x(name)",
     "SELECT name FROM pragma_module_list ORDER BY name"},
    {"is_comps", "CREATE TABLE x(name,value)",
     "WITH options(raw,separator) AS ("
     " SELECT compile_options,instr(compile_options,'=') FROM pragma_compile_options)"
     " SELECT CASE separator WHEN 0 THEN raw ELSE substr(raw,1,separator-1) END,"
     " CASE separator WHEN 0 THEN '' ELSE substr(raw,separator+1) END"
     " FROM options ORDER BY 1"},
    {"is_tables", "CREATE TABLE x(name TEXT,sql TEXT)",
     "SELECT name,sql FROM main.sqlite_schema WHERE " INFOSCHEMA_TABLES " ORDER BY name"},
    {"is_views", "CREATE TABLE x(name TEXT,sql TEXT)",
     "SELECT name,sql FROM main.sqlite_schema WHERE " INFOSCHEMA_VIEWS " ORDER BY name"},
    {"is_indexes", "CREATE TABLE x(name TEXT,tbl_name TEXT,sql TEXT)",
     "SELECT name,tbl_name,sql FROM main.sqlite_schema WHERE " INFOSCHEMA_INDEXES
     " ORDER BY tbl_name,name"},
    {"is_triggers", "CREATE TABLE x(name TEXT,sql TEXT)",
     "SELECT name,sql FROM main.sqlite_schema WHERE " INFOSCHEMA_TRIGGERS " ORDER BY name"},
    {"is_stats", "CREATE TABLE x(name,value)",
     "WITH measurements(position,name,value) AS (VALUES"
     " (1,'sqlite_version',sqlite_version()),"
     " (2,'source_id',sqlite_source_id()),"
     " (3,'schema_version',(SELECT schema_version FROM pragma_schema_version)),"
     " (4,'application_id',(SELECT application_id FROM pragma_application_id)),"
     " (5,'user_version',(SELECT user_version FROM pragma_user_version)),"
     " (6,'journal_mode',(SELECT journal_mode FROM pragma_journal_mode)),"
     " (7,'database_count',(SELECT count(*) FROM pragma_database_list)),"
     " (8,'function_count',(SELECT count(DISTINCT name) FROM pragma_function_list)),"
     " (9,'collation_count',(SELECT count(*) FROM pragma_collation_list)),"
     " (10,'module_count',(SELECT count(*) FROM pragma_module_list)),"
     " (11,'pragma_count',(SELECT count(*) FROM pragma_pragma_list)),"
     " (12,'compile_option_count',(SELECT count(*) FROM pragma_compile_options)),"
     " (13,'table_count',(SELECT count(*) FROM main.sqlite_schema WHERE " INFOSCHEMA_TABLES ")),"
     " (14,'view_count',(SELECT count(*) FROM main.sqlite_schema WHERE " INFOSCHEMA_VIEWS ")),"
     " (15,'index_count',(SELECT count(*) FROM main.sqlite_schema WHERE " INFOSCHEMA_INDEXES ")),"
     " (16,'trigger_count',(SELECT count(*) FROM main.sqlite_schema WHERE " INFOSCHEMA_TRIGGERS "))"
     ") SELECT name,+value AS value FROM measurements ORDER BY position"},
};

static int infoschemaConnect(sqlite3 *db, void *aux, int argc,
                             const char *const *argv, sqlite3_vtab **out,
                             char **err) {
    const InfoschemaDef *def = (const InfoschemaDef *)aux;
    InfoschemaVtab *tab;
    int rc;
    (void)argc;
    (void)argv;
    (void)err;
    *out = 0;
    tab = sqlite3_malloc64(sizeof(*tab));
    if (!tab) return SQLITE_NOMEM;
    memset(tab, 0, sizeof(*tab));
    rc = sqlite3_declare_vtab(db, def->zDecl);
    if (rc == SQLITE_OK) {
        rc = sqlite3_vtab_config(db, SQLITE_VTAB_INNOCUOUS);
    }
    if (rc != SQLITE_OK) {
        sqlite3_free(tab);
        return rc;
    }
    tab->db = db;
    tab->def = def;
    *out = &tab->base;
    return SQLITE_OK;
}

static int infoschemaDisconnect(sqlite3_vtab *tab) {
    sqlite3_free(tab);
    return SQLITE_OK;
}

static int infoschemaBestIndex(sqlite3_vtab *tab, sqlite3_index_info *plan) {
    (void)tab;
    plan->idxNum = 0;
    return SQLITE_OK;
}

static int infoschemaOpen(sqlite3_vtab *tab, sqlite3_vtab_cursor **out) {
    InfoschemaCursor *cur = sqlite3_malloc64(sizeof(*cur));
    *out = 0;
    if (!cur) return SQLITE_NOMEM;
    memset(cur, 0, sizeof(*cur));
    cur->base.pVtab = tab;
    cur->eof = 1;
    *out = &cur->base;
    return SQLITE_OK;
}

static void infoschemaReset(InfoschemaCursor *cur) {
    sqlite3_finalize(cur->stmt);
    cur->stmt = 0;
    cur->rowid = 0;
    cur->eof = 1;
}

static int infoschemaClose(sqlite3_vtab_cursor *cursor) {
    InfoschemaCursor *cur = (InfoschemaCursor *)cursor;
    infoschemaReset(cur);
    sqlite3_free(cur);
    return SQLITE_OK;
}

static int infoschemaNext(sqlite3_vtab_cursor *cursor) {
    InfoschemaCursor *cur = (InfoschemaCursor *)cursor;
    int rc = sqlite3_step(cur->stmt);
    if (rc == SQLITE_ROW) {
        ++cur->rowid;
        cur->eof = 0;
        return SQLITE_OK;
    }
    infoschemaReset(cur);
    return rc == SQLITE_DONE ? SQLITE_OK : rc;
}

static int infoschemaFilter(sqlite3_vtab_cursor *cursor, int idxNum,
                            const char *idxStr, int argc, sqlite3_value **argv) {
    InfoschemaCursor *cur = (InfoschemaCursor *)cursor;
    InfoschemaVtab *tab = (InfoschemaVtab *)cursor->pVtab;
    int rc;
    (void)idxNum;
    (void)idxStr;
    (void)argc;
    (void)argv;
    infoschemaReset(cur);
    rc = sqlite3_prepare_v2(tab->db, tab->def->zSql, -1, &cur->stmt, 0);
    if (rc != SQLITE_OK) {
        infoschemaReset(cur);
        return rc;
    }
    return infoschemaNext(cursor);
}

static int infoschemaEof(sqlite3_vtab_cursor *cursor) {
    return ((InfoschemaCursor *)cursor)->eof;
}

static int infoschemaColumn(sqlite3_vtab_cursor *cursor, sqlite3_context *ctx,
                            int col) {
    InfoschemaCursor *cur = (InfoschemaCursor *)cursor;
    sqlite3_result_value(ctx, sqlite3_column_value(cur->stmt, col));
    return SQLITE_OK;
}

static int infoschemaRowid(sqlite3_vtab_cursor *cursor, sqlite3_int64 *rowid) {
    *rowid = ((InfoschemaCursor *)cursor)->rowid;
    return SQLITE_OK;
}

static const sqlite3_module infoschemaModule = {
    .iVersion = 1,
    .xConnect = infoschemaConnect,
    .xBestIndex = infoschemaBestIndex,
    .xDisconnect = infoschemaDisconnect,
    .xOpen = infoschemaOpen,
    .xClose = infoschemaClose,
    .xFilter = infoschemaFilter,
    .xNext = infoschemaNext,
    .xEof = infoschemaEof,
    .xColumn = infoschemaColumn,
    .xRowid = infoschemaRowid
};

/* Register each definition on this connection and preserve the first failure. */
static int infoschemaInit(sqlite3 *db) {
    size_t i;
    for (i = 0; i < sizeof(infoschemaDefs) / sizeof(infoschemaDefs[0]); ++i) {
        const InfoschemaDef *def = &infoschemaDefs[i];
        int rc = sqlite3_create_module(db, def->zName, &infoschemaModule, (void *)def);
        if (rc != SQLITE_OK) return rc;
    }
    return SQLITE_OK;
}

#ifdef SQLITE_CORE
int sqlite3InfoschemaInit(sqlite3 *db) {
    return infoschemaInit(db);
}
#else
# if defined(_WIN32)
__declspec(dllexport)
# endif
int sqlite3_infoschema_init(sqlite3 *db, char **err, const sqlite3_api_routines *api) {
    SQLITE_EXTENSION_INIT2(api);
    (void)err;
    return infoschemaInit(db);
}
#endif
