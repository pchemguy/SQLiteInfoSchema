/* 
** SQLite Info Schema: live reflection views on an attached in-memory database.
*/ 


/************** Begin  candidate infoschema.h ******************************************/
#ifndef INFOSCHEMA_H
#define INFOSCHEMA_H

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

#define IS_SCHEMA "information_schema"
#define IS_SUFFIX "__demo"
#define IS_SCHEMA_WIDTH (sizeof(IS_SCHEMA) - 1)
#define IS_SUFFIX_WIDTH (sizeof(IS_SUFFIX) - 1)

typedef struct {
    const char *module;
    const char *columns;
    const char *query;
    const char *view;
} Inventory;

typedef struct {
    sqlite3_vtab base;
    sqlite3 *db;
    const Inventory *inventory;
} InfoTable;

typedef struct {
    sqlite3_vtab_cursor base;
    sqlite3_stmt *rows;
    sqlite3_int64 rowid;
    int eof;
} InfoCursor;

typedef struct {
    char schema[sizeof(IS_SCHEMA)];
    int registered;
} Activation;

static const Inventory inventories[] = {
    {
        "infoschema_collations", "CREATE TABLE x(name TEXT)",
        "SELECT name FROM pragma_collation_list ORDER BY name;",
        "CREATE VIEW information_schema.collations__demo AS\n"
        "SELECT * FROM infoschema_collations;"
    },
    {
        "infoschema_compile_options",
        "CREATE TABLE x(name TEXT, value TEXT)",
        "SELECT\n"
        "    iif(pos, substr(name, 1, pos - 1), name) AS name,\n"
        "    iif(pos, substr(name, pos + 1), NULL) AS value\n"
        "FROM (\n"
        "    SELECT compile_options AS name, instr(compile_options, '=') AS pos\n"
        "    FROM pragma_compile_options\n"
        ") AS raw\n"
        "ORDER BY name;",
        "CREATE VIEW information_schema.compile_options__demo AS\n"
        "SELECT * FROM infoschema_compile_options;"
    },
    {
        "infoschema_functions",
        "CREATE TABLE x(name TEXT, builtin INTEGER, type TEXT, enc TEXT, narg INTEGER, flags INTEGER)",
        "SELECT name, builtin, type, enc, narg, flags\n"
        "FROM pragma_function_list\n"
        "ORDER BY builtin, name, narg;",
        "CREATE VIEW information_schema.functions__demo AS\n"
        "SELECT * FROM infoschema_functions;"
    },
    {
        "infoschema_modules",
        "CREATE TABLE x(name TEXT)",
        "SELECT name\n"
        "FROM pragma_module_list\n"
        "WHERE name NOT GLOB 'pragma_*'\n"
        "ORDER BY name;",
        "CREATE VIEW information_schema.modules__demo AS\n"
        "SELECT * FROM infoschema_modules;"
    },
    {
        "infoschema_pragmas",
        "CREATE TABLE x(name TEXT)",
        "SELECT name FROM pragma_pragma_list ORDER BY name;",
        "CREATE VIEW information_schema.pragmas__demo AS\n"
        "SELECT * FROM infoschema_pragmas;"
    },
    {
        "infoschema_databases",
        "CREATE TABLE x(seq INTEGER, name TEXT, file TEXT)",
        "SELECT seq, name, file FROM pragma_database_list\n"
        "ORDER BY seq;",
        "CREATE VIEW information_schema.databases__demo AS\n"
        "SELECT * FROM infoschema_databases;"
    },
    {
        "infoschema_main_schema",
        "CREATE TABLE x(type TEXT, name TEXT, tbl_name TEXT, sql TEXT)",
        "SELECT s.type, s.name, s.tbl_name, s.sql\n"
        "FROM main.sqlite_schema AS s\n"
        "ORDER BY s.type, s.tbl_name, s.name;",
        "CREATE VIEW information_schema.main_schema__demo AS\n"
        "SELECT * FROM infoschema_main_schema;"
    }
};
#define INVENTORY_COUNT ((int)(sizeof(inventories) / sizeof(inventories[0])))

static int infoConnect(sqlite3 *, void *, int, const char *const *,
                       sqlite3_vtab **, char **);
static int infoBestIndex(sqlite3_vtab *, sqlite3_index_info *);
static int infoDisconnect(sqlite3_vtab *);
static int infoOpen(sqlite3_vtab *, sqlite3_vtab_cursor **);
static int infoClose(sqlite3_vtab_cursor *);
static int infoFilter(sqlite3_vtab_cursor *, int, const char *, int, sqlite3_value **);
static int infoNext(sqlite3_vtab_cursor *);
static int infoEof(sqlite3_vtab_cursor *);
static int infoColumn(sqlite3_vtab_cursor *, sqlite3_context *, int);
static int infoRowid(sqlite3_vtab_cursor *, sqlite3_int64 *);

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


#endif /* INFOSCHEMA_H */
/************** End of candidate infoschema.h ******************************************/
/* #include "infoschema.h" */


static int infoConnect(sqlite3 *db, void *aux, int argc, const char *const *argv,
                       sqlite3_vtab **out, char **error) {
    const Inventory *inventory = (const Inventory *)aux;
    InfoTable *table;
    int rc;
    (void)argc; (void)argv; (void)error;
    rc = sqlite3_vtab_config(db, SQLITE_VTAB_INNOCUOUS);
    if (rc == SQLITE_OK) rc = sqlite3_declare_vtab(db, inventory->columns);
    if (rc != SQLITE_OK) return rc;
    table = sqlite3_malloc(sizeof(*table));
    if (!table) return SQLITE_NOMEM;
    memset(table, 0, sizeof(*table));
    table->db = db;
    table->inventory = inventory;
    *out = &table->base;
    return SQLITE_OK;
}

static int infoBestIndex(sqlite3_vtab *table, sqlite3_index_info *plan) {
    (void)table; (void)plan;
    return SQLITE_OK;
}

static int infoDisconnect(sqlite3_vtab *table) {
    sqlite3_free(table);
    return SQLITE_OK;
}

static int infoOpen(sqlite3_vtab *table, sqlite3_vtab_cursor **out) {
    InfoCursor *cursor = sqlite3_malloc(sizeof(*cursor));
    (void)table;
    if (!cursor) return SQLITE_NOMEM;
    memset(cursor, 0, sizeof(*cursor));
    *out = &cursor->base;
    return SQLITE_OK;
}

static int infoClose(sqlite3_vtab_cursor *base) {
    InfoCursor *cursor = (InfoCursor *)base;
    sqlite3_finalize(cursor->rows);
    sqlite3_free(cursor);
    return SQLITE_OK;
}

static int scanError(InfoTable *table, int rc) {
    sqlite3_free(table->base.zErrMsg);
    table->base.zErrMsg = sqlite3_mprintf("%s", sqlite3_errmsg(table->db));
    return rc;
}

static int infoNext(sqlite3_vtab_cursor *base) {
    InfoCursor *cursor = (InfoCursor *)base;
    int rc = sqlite3_step(cursor->rows);
    cursor->eof = rc != SQLITE_ROW;
    if (rc == SQLITE_ROW) ++cursor->rowid;
    if (rc == SQLITE_ROW || rc == SQLITE_DONE) return SQLITE_OK;
    return scanError((InfoTable *)base->pVtab, rc);
}

static int infoFilter(sqlite3_vtab_cursor *base, int idx, const char *name,
                      int argc, sqlite3_value **argv) {
    InfoCursor *cursor = (InfoCursor *)base;
    InfoTable *table = (InfoTable *)base->pVtab;
    int rc;
    (void)idx; (void)name; (void)argc; (void)argv;
    sqlite3_finalize(cursor->rows);
    cursor->rows = NULL;
    cursor->rowid = 0;
    rc = sqlite3_prepare_v2(table->db, table->inventory->query, -1, &cursor->rows, NULL);
    if (rc != SQLITE_OK) return scanError(table, rc);
    return infoNext(base);
}

static int infoEof(sqlite3_vtab_cursor *base) {
    return ((InfoCursor *)base)->eof;
}

static int infoColumn(sqlite3_vtab_cursor *base, sqlite3_context *ctx, int column) {
    sqlite3_result_value(ctx, sqlite3_column_value(((InfoCursor *)base)->rows, column));
    return SQLITE_OK;
}

static int infoRowid(sqlite3_vtab_cursor *base, sqlite3_int64 *rowid) {
    *rowid = ((InfoCursor *)base)->rowid;
    return SQLITE_OK;
}


/* Scan the original template so replacement text is never interpreted again. */

static char *renderView(const char *source, const char *schema, const char *suffix) {
    char *sql = sqlite3_mprintf("%s", source);
    const char *pos;
    size_t schemaLen = strlen(schema), suffixLen = strlen(suffix);
    if (!sql) return NULL;
    for (pos = source; *pos; ++pos) {
        char *slot = sql + (pos - source);
        if (strncmp(pos, IS_SCHEMA, IS_SCHEMA_WIDTH) == 0) {
            memset(slot, ' ', IS_SCHEMA_WIDTH - schemaLen);
            memcpy(slot + IS_SCHEMA_WIDTH - schemaLen, schema, schemaLen);
            pos += IS_SCHEMA_WIDTH - 1;
        } else if (strncmp(pos, IS_SUFFIX, IS_SUFFIX_WIDTH) == 0) {
            memcpy(slot, suffix, suffixLen);
            memset(slot + suffixLen, ' ', IS_SUFFIX_WIDTH - suffixLen);
            pos += IS_SUFFIX_WIDTH - 1;
        }
    }
    return sql;
}


static int readName(sqlite3_value *arg, int isSchema, const char **name) {
    const unsigned char *text;
    int i, length;
    *name = isSchema ? IS_SCHEMA : "";
    if (!arg || sqlite3_value_type(arg) == SQLITE_NULL) return SQLITE_OK;
    if (sqlite3_value_type(arg) != SQLITE_TEXT) return SQLITE_ERROR;
    text = sqlite3_value_text(arg);
    if (!text) return SQLITE_NOMEM;
    length = sqlite3_value_bytes(arg);
    if (!length) return SQLITE_OK;
    if ((size_t)length > (isSchema ? IS_SCHEMA_WIDTH : IS_SUFFIX_WIDTH)) return SQLITE_ERROR;
    for (i = 0; i < length; ++i) {
        int c = text[i];
        if (c == '_' || (c >= 'A' && c <= 'Z') || (c >= 'a' && c <= 'z')) continue;
        if (c >= '0' && c <= '9' && (!isSchema || i > 0)) continue;
        return SQLITE_ERROR;
    }
    if (isSchema && sqlite3_keyword_check((const char *)text, length)) return SQLITE_ERROR;
    *name = (const char *)text;
    return SQLITE_OK;
}


static int infoschemaInitActivate(sqlite3 *db, Activation *state, const char *schema,
                                  const char *suffix, char **error) {
    char attach[64], detach[64];
    int i, rc;
    /* ATTACH survives rollback, while CREATE VIEW in a caller transaction does not. */
    if (!sqlite3_get_autocommit(db)) {
        if (error) *error = sqlite3_mprintf("fresh information schema activation requires autocommit");
        return SQLITE_ERROR;
    }
    sqlite3_snprintf(sizeof(attach), attach, "ATTACH ':memory:' AS %s", schema);
    rc = sqlite3_exec(db, attach, NULL, NULL, error);
    if (rc != SQLITE_OK) return rc;
    for (i = 0; i < INVENTORY_COUNT; ++i) {
        char *sql = renderView(inventories[i].view, schema, suffix);
        rc = sql ? sqlite3_exec(db, sql, NULL, NULL, error) : SQLITE_NOMEM;
        sqlite3_free(sql);
        if (rc != SQLITE_OK) goto failed;
    }
    while (state->registered < INVENTORY_COUNT) {
        const Inventory *item = &inventories[state->registered];
        rc = sqlite3_create_module(db, item->module, &infoModule, (void *)item);
        if (rc != SQLITE_OK) goto failed;
        ++state->registered;
    }
    memcpy(state->schema, schema, strlen(schema) + 1);
    return SQLITE_OK;

failed:
    sqlite3_snprintf(sizeof(detach), detach, "DETACH %s", schema);
    {
        char *cleanup = NULL;
        int detachRc = sqlite3_exec(db, detach, NULL, NULL, &cleanup);
        if (detachRc != SQLITE_OK && error) {
            char *detail = sqlite3_mprintf("%s; could not detach %s: %s",
                *error ? *error : sqlite3_errstr(rc), schema,
                cleanup ? cleanup : sqlite3_errstr(detachRc));
            sqlite3_free(*error);
            *error = detail;
        }
        sqlite3_free(cleanup);
    }
    return rc;
}


static void activateSql(sqlite3_context *ctx, int argc, sqlite3_value **argv) {
    sqlite3 *db = sqlite3_context_db_handle(ctx);
    Activation *state = sqlite3_user_data(ctx);
    const char *schema, *suffix;
    char *error = NULL;
    int rc;
    if (argc > 2) {
        sqlite3_result_error(ctx, "isa accepts up to two arguments", -1);
        return;
    }
    if (state->schema[0] && sqlite3_db_readonly(db, state->schema) >= 0) return;
    rc = readName(argc > 0 ? argv[0] : NULL, 1, &schema);
    if (rc == SQLITE_OK) rc = readName(argc > 1 ? argv[1] : NULL, 0, &suffix);
    if (rc == SQLITE_ERROR) {
        sqlite3_result_error(ctx, "invalid information schema name or view suffix", -1);
        return;
    }
    if (rc == SQLITE_OK) rc = infoschemaInitActivate(db, state, schema, suffix, &error);
    if (rc != SQLITE_OK) {
        sqlite3_result_error(ctx, error ? error : sqlite3_errstr(rc), -1);
        sqlite3_result_error_code(ctx, rc);
    }
    sqlite3_free(error);
}


#ifndef SQLITE_OMIT_INFOSCHEMA_AUTOACTIVATE
static int omitAutoactivate(void) {
#ifdef _WIN32
    wchar_t value[2];
    return GetEnvironmentVariableW(L"OMIT_INFOSCHEMA_AUTOACTIVATE", value, 2) != 0;
#else
    const char *value = getenv("OMIT_INFOSCHEMA_AUTOACTIVATE");
    return value && *value;
#endif /* _WIN32 */
}
#endif  /* SQLITE_OMIT_INFOSCHEMA_AUTOACTIVATE */


static int infoschemaInit(sqlite3 *db, char **error) {
    Activation *state = sqlite3_malloc(sizeof(*state));
    int registered, attached, rc = SQLITE_OK;
    if (!state) return SQLITE_NOMEM;
    memset(state, 0, sizeof(*state));
#ifndef SQLITE_OMIT_INFOSCHEMA_AUTOACTIVATE
    if (!omitAutoactivate()) rc = infoschemaInitActivate(db, state, IS_SCHEMA, "", error);
#else
    (void)error;
#endif
    registered = state->registered;
    attached = state->schema[0] != 0;
    if (rc == SQLITE_OK) {
        rc = sqlite3_create_function_v2(db, "isa", -1, SQLITE_UTF8 | SQLITE_DIRECTONLY,
                                        state, activateSql, NULL, NULL, sqlite3_free);
        if (rc == SQLITE_OK) return rc;
        /* SQLite has already called the destructor on registration failure. */
    } else {
        sqlite3_free(state);
    }
    if (attached) sqlite3_exec(db, "DETACH " IS_SCHEMA, NULL, NULL, NULL);
    while (registered > 0) {
        sqlite3_create_module(db, inventories[--registered].module, NULL, NULL);
    }
    return rc;
}


#ifdef SQLITE_CORE


int sqlite3InfoschemaInit(sqlite3 *db) {
    return infoschemaInit(db, NULL);
}


#else


# ifdef _WIN32
__declspec(dllexport)
# endif
int sqlite3_infoschema_init(sqlite3 *db, char **error, const sqlite3_api_routines *api) {
    SQLITE_EXTENSION_INIT2(api);
    return infoschemaInit(db, error);
}


#endif /* SQLITE_CORE */
