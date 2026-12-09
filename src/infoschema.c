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

#if defined(SQLITE_CORE) && defined(SQLITE_AMALGAMATION)
# define IS_MEMORY_DATABASE "file::memory:?mode=memory&cache=private"
#else
# define IS_MEMORY_DATABASE ":memory:"
#endif
#define IS_ATTACH_SQL "ATTACH '" IS_MEMORY_DATABASE "' AS "

#define IS_SCHEMA "information_schema"
#define IS_SUFFIX "__demo"
#define IS_SCHEMA_WIDTH (sizeof(IS_SCHEMA) - 1)
#define IS_SUFFIX_WIDTH (sizeof(IS_SUFFIX) - 1)

typedef struct {
    const char *moduleName;
    const char *tableDeclaration;
    const char *selectSql;
    const char *viewTemplate;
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
    char activeSchema[sizeof(IS_SCHEMA)];
    int registeredModules;
} Activation;

typedef enum {
    SCHEMA_NAME,
    VIEW_SUFFIX
} NameKind;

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
    }
};
#define INVENTORY_COUNT ((int)(sizeof(inventories) / sizeof(inventories[0])))

static int infoConnect(sqlite3 *db, void *aux, int argc, const char *const *argv,
                       sqlite3_vtab **out, char **error);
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

    (void)argc;
    (void)argv;
    (void)error;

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


static int infoBestIndex(sqlite3_vtab *table, sqlite3_index_info *plan) {
    /* All inventories use a full scan. SQLite applies caller constraints. */
    (void)table;
    (void)plan;
    return SQLITE_OK;
}


static int infoDisconnect(sqlite3_vtab *table) {
    sqlite3_free(table);
    return SQLITE_OK;
}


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
    rc = sqlite3_prepare_v2(table->db, table->inventory->selectSql, -1, &cursor->rows, NULL);
    if (rc != SQLITE_OK) {
        return scanError(table, rc);
    }
    return infoNext(base);
}


static int infoEof(sqlite3_vtab_cursor *base) {
    return ((InfoCursor *)base)->eof;
}


static int infoColumn(sqlite3_vtab_cursor *base, sqlite3_context *ctx, int column) {
    InfoCursor *cursor = (InfoCursor *)base;
    sqlite3_value *value = sqlite3_column_value(cursor->rows, column);

    sqlite3_result_value(ctx, value);
    return SQLITE_OK;
}


static int infoRowid(sqlite3_vtab_cursor *base, sqlite3_int64 *rowid) {
    *rowid = ((InfoCursor *)base)->rowid;
    return SQLITE_OK;
}


/* Scan the original template so replacement text is never interpreted again. */
static char *renderView(const char *source, const char *schema, const char *suffix) {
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

        if (strncmp(input, IS_SCHEMA, IS_SCHEMA_WIDTH) == 0) {
            memset(output, ' ', schemaPadding);
            memcpy(output + schemaPadding, schema, schemaLength);
            offset += IS_SCHEMA_WIDTH;
        } else if (strncmp(input, IS_SUFFIX, IS_SUFFIX_WIDTH) == 0) {
            memcpy(output, suffix, suffixLength);
            memset(output + suffixLength, ' ', IS_SUFFIX_WIDTH - suffixLength);
            offset += IS_SUFFIX_WIDTH;
        } else {
            ++offset;
        }
    }
    return sql;
}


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


static int createInventoryViews(sqlite3 *db, const char *schema, const char *suffix,
                                char **error) {
    int i;

    for (i = 0; i < INVENTORY_COUNT; ++i) {
        char *sql = renderView(inventories[i].viewTemplate, schema, suffix);
        int rc;

        if (!sql) {
            return SQLITE_NOMEM;
        }
        rc = sqlite3_exec(db, sql, NULL, NULL, error);
        sqlite3_free(sql);
        if (rc != SQLITE_OK) {
            return rc;
        }
    }
    return SQLITE_OK;
}


static int registerInventoryModules(sqlite3 *db, Activation *state) {
    /* Modules survive DETACH. Resume at the first unregistered module. */
    while (state->registeredModules < INVENTORY_COUNT) {
        const Inventory *item = &inventories[state->registeredModules];
        int rc = sqlite3_create_module(db, item->moduleName, &infoModule, (void *)item);

        if (rc != SQLITE_OK) {
            return rc;
        }
        ++state->registeredModules;
    }
    return SQLITE_OK;
}


static void detachAfterFailure(sqlite3 *db, const char *schema, int activationRc,
                               char **error) {
    char detach[sizeof("DETACH ") + IS_SCHEMA_WIDTH];
    char *cleanupError = NULL;
    int rc;

    sqlite3_snprintf(sizeof(detach), detach, "DETACH %s", schema);
    rc = sqlite3_exec(db, detach, NULL, NULL, &cleanupError);
    if (rc != SQLITE_OK && error) {
        const char *cause = *error ? *error : sqlite3_errstr(activationRc);
        const char *cleanup = cleanupError ? cleanupError : sqlite3_errstr(rc);
        char *detail = sqlite3_mprintf("%s; could not detach %s: %s", cause, schema, cleanup);

        sqlite3_free(*error);
        *error = detail;
    }
    sqlite3_free(cleanupError);
}


static int attachInformationSchema(sqlite3 *db, const char *schema, char **error) {
    char attach[sizeof(IS_ATTACH_SQL) + IS_SCHEMA_WIDTH];
#if defined(SQLITE_CORE) && defined(SQLITE_AMALGAMATION)
    unsigned int savedFlags = db->openFlags;
    int rc;
#endif

    sqlite3_snprintf(sizeof(attach), attach, IS_ATTACH_SQL "%s", schema);
#if defined(SQLITE_CORE) && defined(SQLITE_AMALGAMATION)
    /* Enable URI parsing only for this private in-memory attachment. */
    db->openFlags = savedFlags | SQLITE_OPEN_URI;
    rc = sqlite3_exec(db, attach, NULL, NULL, error);
    db->openFlags = savedFlags;
    return rc;
#else
    return sqlite3_exec(db, attach, NULL, NULL, error);
#endif
}


#if defined(SQLITE_CORE) && defined(SQLITE_AMALGAMATION)
/* ATTACH survives caller rollback. Keep its initial views with it by finishing
   only the new private database's transaction. */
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


static int infoschemaInitActivate(sqlite3 *db, Activation *state, const char *schema,
                                  const char *suffix, char **error) {
    int rc;

#if !defined(SQLITE_CORE) || !defined(SQLITE_AMALGAMATION)
    /* The public API cannot commit a single attached database. */
    if (!sqlite3_get_autocommit(db)) {
        if (error) {
            *error = sqlite3_mprintf("fresh information schema activation requires autocommit");
        }
        return SQLITE_ERROR;
    }
#endif

    rc = attachInformationSchema(db, schema, error);
    if (rc != SQLITE_OK) {
        return rc;
    }

    rc = createInventoryViews(db, schema, suffix, error);
    if (rc == SQLITE_OK) {
        rc = registerInventoryModules(db, state);
    }
#if defined(SQLITE_CORE) && defined(SQLITE_AMALGAMATION)
    if (!sqlite3_get_autocommit(db)) {
        rc = finishAttachedSchema(db, schema, rc);
    }
#endif
    if (rc != SQLITE_OK) {
        detachAfterFailure(db, schema, rc, error);
        return rc;
    }

    memcpy(state->activeSchema, schema, strlen(schema) + 1);
    return SQLITE_OK;
}


static void activateSql(sqlite3_context *ctx, int argc, sqlite3_value **argv) {
    sqlite3 *db = sqlite3_context_db_handle(ctx);
    Activation *state = sqlite3_user_data(ctx);
    const char *schema = IS_SCHEMA;
    const char *suffix = "";
    char *error = NULL;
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
        rc = infoschemaInitActivate(db, state, schema, suffix, &error);
    }
    if (rc != SQLITE_OK) {
        sqlite3_result_error(ctx, error ? error : sqlite3_errstr(rc), -1);
        sqlite3_result_error_code(ctx, rc);
    }
    sqlite3_free(error);
}


#ifndef SQLITE_OMIT_INFOSCHEMA_AUTOACTIVATE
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


static int autoactivate(sqlite3 *db, Activation *state, char **error) {
    char schema[sizeof(IS_SCHEMA)];
    char suffix[sizeof(IS_SUFFIX)];
    int rc = readStartupName(SCHEMA_NAME, schema);

    if (rc == SQLITE_OK) {
        rc = readStartupName(VIEW_SUFFIX, suffix);
    }
    if (rc != SQLITE_OK) {
        if (error) {
            *error = sqlite3_mprintf("invalid information schema name or view suffix");
        }
        return rc;
    }
    return infoschemaInitActivate(db, state, schema, suffix, error);
}
#endif  /* SQLITE_OMIT_INFOSCHEMA_AUTOACTIVATE */


static int infoschemaInit(sqlite3 *db, char **error) {
    Activation *state = sqlite3_malloc(sizeof(*state));
    int registeredModules;
    char attached[sizeof(IS_SCHEMA)];
    int rc = SQLITE_OK;

    if (!state) {
        return SQLITE_NOMEM;
    }
    memset(state, 0, sizeof(*state));
#ifndef SQLITE_OMIT_INFOSCHEMA_AUTOACTIVATE
    if (!omitAutoactivate()) {
        rc = autoactivate(db, state, error);
    }
#else
    (void)error;
#endif
    /* Registration transfers state to SQLite, even when registration fails.
       Save the cleanup information before making that call. */
    registeredModules = state->registeredModules;
    memcpy(attached, state->activeSchema, sizeof(attached));
    if (rc == SQLITE_OK) {
        rc = sqlite3_create_function_v2(db, "isa", -1, SQLITE_UTF8 | SQLITE_DIRECTONLY,
                                        state, activateSql, NULL, NULL, sqlite3_free);
        if (rc == SQLITE_OK) {
            return rc;
        }
    } else {
        sqlite3_free(state);
    }
    if (attached[0]) {
        detachAfterFailure(db, attached, rc, error);
    }
    while (registeredModules > 0) {
        --registeredModules;
        sqlite3_create_module(db, inventories[registeredModules].moduleName, NULL, NULL);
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
