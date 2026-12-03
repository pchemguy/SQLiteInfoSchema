/*
** Read-only, eponymous virtual tables for SQLite's reflection queries.
*/
#ifndef SQLITE_CORE
# include "sqlite3ext.h"
  SQLITE_EXTENSION_INIT1
#else
# include "sqlite3.h"
#endif
#include <stdint.h>
#include <stdlib.h>
#include <string.h>

#ifndef SQLITE_OMIT_INFOSCHEMA_AUTOACTIVATE
# ifdef _WIN32
#  include <windows.h>
# endif
#endif

typedef struct {
    const char *zName;
    const char *zDecl;
    const char *zSql;
} InfoschemaDef;

typedef struct {
    sqlite3_vtab base;
    sqlite3 *db;
    const InfoschemaDef *def;
    char *catalogSchema;
    int schemaColumn;
} InfoschemaVtab;

typedef struct {
    sqlite3_vtab_cursor base;
    sqlite3_stmt *stmt;
    sqlite3_int64 rowid;
    int eof;
} InfoschemaCursor;

static const InfoschemaDef infoschemaDefs[] = {
    {"is__main_sqlite_schema", "CREATE TABLE x(rowid INTEGER,type TEXT,name TEXT,tbl_name TEXT,sql TEXT)",
     "SELECT rowid, type, name, tbl_name, sql FROM main.sqlite_schema "
     "ORDER BY type, tbl_name, name"},
    {"is__functions", "CREATE TABLE x(name,builtin,type,enc,narg,flags)",
     "SELECT name,builtin,type,enc,narg,flags FROM pragma_function_list "
     "ORDER BY builtin,name,narg"},
    {"is__databases", "CREATE TABLE x(seq,name,file)",
     "SELECT seq,name,file FROM pragma_database_list"},
    {"is__collations", "CREATE TABLE x(seq,name)",
     "SELECT seq,name FROM pragma_collation_list ORDER BY seq"},
    {"is__pragmas", "CREATE TABLE x(name)",
     "SELECT name FROM pragma_pragma_list ORDER BY name"},
    {"is__modules", "CREATE TABLE x(name)",
     "SELECT name FROM pragma_module_list WHERE name NOT GLOB 'is__*' ORDER BY name"},
    {"is__compile_options", "CREATE TABLE x(name,value)",
     "SELECT iif(sep = 0, raw, substr(raw, 1, sep - 1)) AS name, "
     "iif(sep = 0, '', substr(raw, sep + 1)) AS value "
     "FROM (SELECT compile_options AS raw, instr(compile_options, '=') AS sep "
     "FROM pragma_compile_options) ORDER BY name"},
    {"is__tables", "CREATE TABLE x(name TEXT,sql TEXT)",
     "SELECT name,sql FROM main.sqlite_schema "
     "WHERE type='table' AND name NOT GLOB 'sqlite_*' ORDER BY name"},
    {"is__views", "CREATE TABLE x(name TEXT,sql TEXT)",
     "SELECT name,sql FROM main.sqlite_schema WHERE type='view' ORDER BY name"},
    {"is__indexes", "CREATE TABLE x(name TEXT,tbl_name TEXT,sql TEXT)",
     "SELECT name,tbl_name,sql FROM main.sqlite_schema "
     "WHERE type='index' AND name NOT GLOB 'sqlite_*' ORDER BY tbl_name,name"},
    {"is__triggers", "CREATE TABLE x(name TEXT,sql TEXT)",
     "SELECT name,sql FROM main.sqlite_schema WHERE type='trigger' ORDER BY name"},
    {"is__stats", "CREATE TABLE x(name,value)",
     "WITH measurements(position,name,value) AS (VALUES"
     " (1,'sqlite_version',sqlite_version()),"
     " (2,'source_id',sqlite_source_id()),"
     " (3,'schema_version',(SELECT schema_version FROM pragma_schema_version)),"
     " (4,'application_id',(SELECT application_id FROM pragma_application_id)),"
     " (5,'user_version',(SELECT user_version FROM pragma_user_version)),"
     " (6,'journal_mode',(SELECT journal_mode FROM pragma_journal_mode)),"
     " (7,'databases',(SELECT count(*) FROM is__databases)),"
     " (8,'functions_distinct',(SELECT count(DISTINCT name) FROM is__functions)),"
     " (9,'collations',(SELECT count(*) FROM is__collations)),"
     " (10,'modules',(SELECT count(*) FROM is__modules)),"
     " (11,'pragmas',(SELECT count(*) FROM is__pragmas)),"
     " (12,'compile_options',(SELECT count(*) FROM is__compile_options)),"
     " (13,'tables',(SELECT count(*) FROM is__tables)),"
     " (14,'views',(SELECT count(*) FROM is__views)),"
     " (15,'indexes',(SELECT count(*) FROM is__indexes)),"
     " (16,'triggers',(SELECT count(*) FROM is__triggers))"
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
    sqlite3_free(((InfoschemaVtab *)tab)->catalogSchema);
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

static int infoschemaScan(InfoschemaCursor *cur, sqlite3 *db, const char *sql) {
    int rc = sqlite3_prepare_v2(db, sql, -1, &cur->stmt, 0);
    if (rc != SQLITE_OK) {
        infoschemaReset(cur);
        return rc;
    }
    return infoschemaNext(&cur->base);
}

static int infoschemaFilter(sqlite3_vtab_cursor *cursor, int idxNum,
                            const char *idxStr, int argc, sqlite3_value **argv) {
    InfoschemaCursor *cur = (InfoschemaCursor *)cursor;
    InfoschemaVtab *tab = (InfoschemaVtab *)cursor->pVtab;
    (void)idxNum;
    (void)idxStr;
    (void)argc;
    (void)argv;
    infoschemaReset(cur);
    return infoschemaScan(cur, tab->db, tab->def->zSql);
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

typedef struct {
    char *name;
    char *viewSql;
} InfoschemaActivation;

typedef struct {
    const char *saved;
    const char *desired;
    int hasSaved;
    int hasDesired;
} InfoschemaAttachments;

static const char infoschemaActivationKey[] = "SQLiteInfoSchema.activation";
static const char infoschemaDefaultName[] = "information_schema";

static void infoschemaFreeActivation(void *data) {
    InfoschemaActivation *state = data;
    sqlite3_free(state->name);
    sqlite3_free(state->viewSql);
    sqlite3_free(state);
}

static int infoschemaActivationError(char **error, const char *message) {
    *error = sqlite3_mprintf("isa: %s", message);
    return *error ? SQLITE_ERROR : SQLITE_NOMEM;
}

static int infoschemaIdentifierStart(unsigned char c) {
    return c == '_' || c >= 0x80 || (c >= 'A' && c <= 'Z') ||
           (c >= 'a' && c <= 'z');
}

static int infoschemaIdentifier(const char *text) {
    const unsigned char *p = (const unsigned char *)text;
    if (!infoschemaIdentifierStart(*p) || strncmp(text, "\xef\xbb\xbf", 3) == 0) {
        return 0;
    }
    for (++p; *p; ++p) {
        if (!infoschemaIdentifierStart(*p) && *p != '$' && (*p < '0' || *p > '9')) {
            return 0;
        }
    }
    return 1;
}

enum { INFOSCHEMA_CATALOG_SCHEMA_COLUMN = 5 };

static const InfoschemaDef infoschemaCatalogDef = {
    "pragma_schema",
    "CREATE TABLE x(rowid INTEGER,type TEXT,name TEXT,tbl_name TEXT,sql TEXT,schema_name TEXT HIDDEN)",
    "SELECT rowid, type, name, tbl_name, sql, %Q "
    "FROM \"%w\".sqlite_schema ORDER BY type, tbl_name, name"
};

enum { INFOSCHEMA_COMPILE_OPTIONS = 0, INFOSCHEMA_STATS = 1, INFOSCHEMA_NO_SCHEMA_COLUMN = -1 };

static const struct {
    InfoschemaDef def;
    int schemaColumn;
} infoschemaNamedDefs[] = {
    [INFOSCHEMA_COMPILE_OPTIONS] = {
        {"compile_options", "CREATE TABLE x(name,value)", "PRAGMA compile_options"},
        INFOSCHEMA_NO_SCHEMA_COLUMN},
    [INFOSCHEMA_STATS] = {
        {"stats", "CREATE TABLE x(name,value,schema_name TEXT HIDDEN)",
         "WITH catalog(tables,views,indexes,triggers) AS ("
         " SELECT count(CASE WHEN type='table' AND name NOT GLOB 'sqlite_*' THEN 1 END),"
         "        count(CASE WHEN type='view' THEN 1 END),"
         "        count(CASE WHEN type='index' AND name NOT GLOB 'sqlite_*' THEN 1 END),"
         "        count(CASE WHEN type='trigger' THEN 1 END)"
         " FROM \"%w\".sqlite_schema"
         "), measurements(position,name,value) AS (VALUES"
         " (1,'sqlite_version',sqlite_version()),"
         " (2,'source_id',sqlite_source_id()),"
         " (3,'schema_version',?2),"
         " (4,'application_id',?3),"
         " (5,'user_version',?4),"
         " (6,'journal_mode',?5),"
         " (7,'databases',?6),"
         " (8,'functions_distinct',?7),"
         " (9,'collations',?8),"
         " (10,'modules',?9),"
         " (11,'pragmas',?10),"
         " (12,'compile_options',?11),"
         " (13,'tables',(SELECT tables FROM catalog)),"
         " (14,'views',(SELECT views FROM catalog)),"
         " (15,'indexes',(SELECT indexes FROM catalog)),"
         " (16,'triggers',(SELECT triggers FROM catalog))"
         ") SELECT name,+value AS value,?1 FROM measurements ORDER BY position"},
        2},
    {{"module_list", "CREATE TABLE x(name TEXT)", "PRAGMA module_list"},
     INFOSCHEMA_NO_SCHEMA_COLUMN},
    {{"collation_list", "CREATE TABLE x(seq,name)", "PRAGMA collation_list"},
     INFOSCHEMA_NO_SCHEMA_COLUMN},
    {{"function_list", "CREATE TABLE x(name,builtin,type,enc,narg,flags)", "PRAGMA function_list"},
     INFOSCHEMA_NO_SCHEMA_COLUMN},
    {{"pragma_list", "CREATE TABLE x(name)", "PRAGMA pragma_list"},
     INFOSCHEMA_NO_SCHEMA_COLUMN},
    {{"database_list", "CREATE TABLE x(seq,name,file)", "PRAGMA database_list"},
     INFOSCHEMA_NO_SCHEMA_COLUMN},
    {{"tables", "CREATE TABLE x(name TEXT,sql TEXT,schema_name TEXT HIDDEN)",
      "SELECT name,sql,%Q FROM \"%w\".sqlite_schema "
      "WHERE type='table' AND name NOT GLOB 'sqlite_*' ORDER BY name"}, 2},
    {{"views", "CREATE TABLE x(name TEXT,sql TEXT,schema_name TEXT HIDDEN)",
      "SELECT name,sql,%Q FROM \"%w\".sqlite_schema WHERE type='view' ORDER BY name"}, 2},
    {{"indexes", "CREATE TABLE x(name TEXT,tbl_name TEXT,sql TEXT,schema_name TEXT HIDDEN)",
      "SELECT name,tbl_name,sql,%Q FROM \"%w\".sqlite_schema "
      "WHERE type='index' AND name NOT GLOB 'sqlite_*' ORDER BY tbl_name,name"}, 3},
    {{"triggers", "CREATE TABLE x(name TEXT,sql TEXT,schema_name TEXT HIDDEN)",
      "SELECT name,sql,%Q FROM \"%w\".sqlite_schema WHERE type='trigger' ORDER BY name"}, 2},
};

static const char infoschemaWhitespace[] = " \t\r\n\f\v";

static int infoschemaParseCatalogName(const char *arg, char **schema) {
    size_t len;
    char *read, *write;
    char quote, close;
    *schema = 0;
    arg += strspn(arg, infoschemaWhitespace);
    len = strlen(arg);
    while (len && strchr(infoschemaWhitespace, arg[len - 1])) --len;
    if (!len) return SQLITE_OK;

    *schema = sqlite3_mprintf("%.*s", (int)len, arg);
    if (!*schema) return SQLITE_NOMEM;
    quote = **schema;
    if (quote == '\'' || quote == '"' || quote == '`' || quote == '[') {
        close = quote == '[' ? ']' : quote;
        if (len < 2 || (*schema)[len - 1] != close) goto invalid;
        (*schema)[len - 1] = 0;
        write = *schema;
        for (read = *schema + 1; *read; ++read) {
            if (*read == close) {
                if (quote == '[' || read[1] != close) goto invalid;
                ++read;
            }
            *write++ = *read;
        }
        *write = 0;
        if ((*schema)[strspn(*schema, infoschemaWhitespace)]) return SQLITE_OK;
    } else {
        if (!infoschemaIdentifier(*schema)) goto invalid;
        if (sqlite3_stricmp(*schema, "NULL") != 0) return SQLITE_OK;
    }
    sqlite3_free(*schema);
    *schema = 0;
    return SQLITE_OK;

invalid:
    sqlite3_free(*schema);
    *schema = 0;
    return SQLITE_ERROR;
}

static int infoschemaCatalogError(char **error, const char *message) {
    *error = sqlite3_mprintf("pragma_schema: %s", message);
    return *error ? SQLITE_ERROR : SQLITE_NOMEM;
}

static int infoschemaCatalogConnect(sqlite3 *db, void *aux, int argc,
                                    const char *const *argv, sqlite3_vtab **out,
                                    char **error) {
    const InfoschemaDef *def = aux;
    char *schema = 0;
    int schemaColumn = INFOSCHEMA_CATALOG_SCHEMA_COLUMN;
    int rc;
    *out = 0;
    if (argc > 5) {
        return infoschemaCatalogError(error, "expected a schema name and optional catalog or inventory source");
    }
    if (argc == 5) {
        char *source;
        size_t i;
        rc = infoschemaParseCatalogName(argv[4], &source);
        if (rc == SQLITE_NOMEM) return rc;
        for (i = 0; source && i < sizeof(infoschemaNamedDefs) / sizeof(*infoschemaNamedDefs); ++i) {
            if (sqlite3_stricmp(source, infoschemaNamedDefs[i].def.zName) == 0) {
                def = &infoschemaNamedDefs[i].def;
                schemaColumn = infoschemaNamedDefs[i].schemaColumn;
                break;
            }
        }
        sqlite3_free(source);
        if (def == &infoschemaCatalogDef) {
            return infoschemaCatalogError(error, "expected tables, views, indexes, triggers, stats, "
                "module_list, collation_list, compile_options, function_list, pragma_list or database_list");
        }
    }
    if (argc >= 4) {
        rc = infoschemaParseCatalogName(argv[3], &schema);
        if (rc == SQLITE_ERROR) {
            return infoschemaCatalogError(error, "expected an optional schema name");
        }
        if (rc != SQLITE_OK) return rc;
    }
    rc = infoschemaConnect(db, (void *)def, argc, argv, out, error);
    if (rc == SQLITE_OK) {
        InfoschemaVtab *tab = (InfoschemaVtab *)*out;
        tab->schemaColumn = schemaColumn;
        if (schemaColumn != INFOSCHEMA_NO_SCHEMA_COLUMN) {
            tab->catalogSchema = schema;
            schema = 0;
        }
    }
    sqlite3_free(schema);
    return rc;
}

static int infoschemaCatalogBestIndex(sqlite3_vtab *tab, sqlite3_index_info *plan) {
    int schemaColumn = ((InfoschemaVtab *)tab)->schemaColumn;
    int i, hasSchemaArgument = 0;
    if (schemaColumn == INFOSCHEMA_NO_SCHEMA_COLUMN) {
        return infoschemaBestIndex(tab, plan);
    }
    for (i = 0; i < plan->nConstraint; ++i) {
        const struct sqlite3_index_constraint *constraint = &plan->aConstraint[i];
        if (constraint->iColumn != schemaColumn ||
            constraint->op != SQLITE_INDEX_CONSTRAINT_EQ) continue;
        hasSchemaArgument = 1;
        if (constraint->usable) {
            plan->aConstraintUsage[i].argvIndex = 1;
            plan->aConstraintUsage[i].omit = 1;
            return SQLITE_OK;
        }
    }
    /* A correlated schema argument must be available before starting this scan. */
    return hasSchemaArgument ? SQLITE_CONSTRAINT : SQLITE_OK;
}

/* Match SQL's default binary comparison for DISTINCT function names. */
static int infoschemaCompareNames(const void *left, const void *right) {
    return strcmp(*(char *const *)left, *(char *const *)right);
}

static int infoschemaStatsFunctionCount(sqlite3 *db, sqlite3_int64 *count) {
    sqlite3_stmt *stmt = 0;
    char **names = 0;
    size_t size = 0, capacity = 0, i;
    int rc = sqlite3_prepare_v2(db, "PRAGMA function_list", -1, &stmt, 0);
    if (rc != SQLITE_OK) return rc;
    while ((rc = sqlite3_step(stmt)) == SQLITE_ROW) {
        const unsigned char *name = sqlite3_column_text(stmt, 0);
        if (!name) {
            rc = SQLITE_NOMEM;
            break;
        }
        if (size == capacity) {
            char **grown;
            if (capacity > SIZE_MAX / 2 / sizeof(*names)) {
                rc = SQLITE_NOMEM;
                break;
            }
            capacity = capacity ? 2 * capacity : 64;
            grown = sqlite3_realloc64(names, capacity * sizeof(*names));
            if (!grown) {
                rc = SQLITE_NOMEM;
                break;
            }
            names = grown;
        }
        names[size] = sqlite3_mprintf("%s", (const char *)name);
        if (!names[size]) {
            rc = SQLITE_NOMEM;
            break;
        }
        ++size;
    }
    sqlite3_finalize(stmt);
    if (rc == SQLITE_DONE) {
        *count = size != 0;
        if (size > 1) {
            qsort(names, size, sizeof(*names), infoschemaCompareNames);
            for (i = 1; i < size; ++i) {
                if (strcmp(names[i-1], names[i]) != 0) ++*count;
            }
        }
        rc = SQLITE_OK;
    }
    for (i = 0; i < size; ++i) sqlite3_free(names[i]);
    sqlite3_free(names);
    return rc;
}

static int infoschemaStatsInventoryCount(sqlite3 *db, const char *sql,
                                        int excludeShortcuts, sqlite3_int64 *count) {
    sqlite3_stmt *stmt = 0;
    int rc = sqlite3_prepare_v2(db, sql, -1, &stmt, 0);
    if (rc != SQLITE_OK) return rc;
    *count = 0;
    while ((rc = sqlite3_step(stmt)) == SQLITE_ROW) {
        if (excludeShortcuts) {
            const unsigned char *name = sqlite3_column_text(stmt, 0);
            if (!name) {
                rc = SQLITE_NOMEM;
                break;
            }
            if (sqlite3_strglob("is__*", (const char *)name) == 0) continue;
        }
        ++*count;
    }
    sqlite3_finalize(stmt);
    return rc == SQLITE_DONE ? SQLITE_OK : rc;
}

static int infoschemaStatsBindHeader(sqlite3 *db, sqlite3_stmt *result, int parameter,
                                    const char *schema, const char *pragmaName) {
    sqlite3_stmt *stmt = 0;
    char *sql = sqlite3_mprintf("PRAGMA \"%w\".%s", schema, pragmaName);
    int rc;
    if (!sql) return SQLITE_NOMEM;
    rc = sqlite3_prepare_v2(db, sql, -1, &stmt, 0);
    sqlite3_free(sql);
    if (rc == SQLITE_OK) {
        rc = sqlite3_step(stmt);
        if (rc == SQLITE_ROW) {
            rc = sqlite3_bind_value(result, parameter, sqlite3_column_value(stmt, 0));
        } else if (rc == SQLITE_DONE) {
            rc = SQLITE_ERROR;
        }
    }
    sqlite3_finalize(stmt);
    return rc;
}

static int infoschemaStatsFilter(InfoschemaCursor *cur, InfoschemaVtab *tab,
                                const char *schema) {
    static const char *const headers[] = {
        "schema_version", "application_id", "user_version", "journal_mode"
    };
    static const struct {
        const char *sql;
        int parameter;
        int excludeShortcuts;
    } inventories[] = {
        {"PRAGMA database_list", 6, 0},
        {"PRAGMA collation_list", 8, 0},
        {"PRAGMA module_list", 9, 1},
        {"PRAGMA pragma_list", 10, 0},
        {"PRAGMA compile_options", 11, 0}
    };
    sqlite3_int64 count;
    char *sql = sqlite3_mprintf(tab->def->zSql, schema);
    int rc;
    size_t i;
    if (!sql) return SQLITE_NOMEM;

    /* Preparing the qualified catalog also checks that the schema exists. */
    rc = sqlite3_prepare_v2(tab->db, sql, -1, &cur->stmt, 0);
    sqlite3_free(sql);
    if (rc == SQLITE_OK) rc = sqlite3_bind_text(cur->stmt, 1, schema, -1, SQLITE_TRANSIENT);
    for (i = 0; rc == SQLITE_OK && i < sizeof(headers) / sizeof(*headers); ++i) {
        rc = infoschemaStatsBindHeader(tab->db, cur->stmt, (int)i + 2, schema, headers[i]);
    }
    if (rc == SQLITE_OK) {
        rc = infoschemaStatsFunctionCount(tab->db, &count);
        if (rc == SQLITE_OK) rc = sqlite3_bind_int64(cur->stmt, 7, count);
    }
    for (i = 0; rc == SQLITE_OK && i < sizeof(inventories) / sizeof(*inventories); ++i) {
        rc = infoschemaStatsInventoryCount(tab->db, inventories[i].sql,
                                          inventories[i].excludeShortcuts, &count);
        if (rc == SQLITE_OK) rc = sqlite3_bind_int64(cur->stmt, inventories[i].parameter, count);
    }
    if (rc != SQLITE_OK) {
        infoschemaReset(cur);
        return rc;
    }
    return infoschemaNext(&cur->base);
}

static int infoschemaCatalogFilter(sqlite3_vtab_cursor *cursor, int idxNum,
                                   const char *idxStr, int argc, sqlite3_value **argv) {
    InfoschemaCursor *cur = (InfoschemaCursor *)cursor;
    InfoschemaVtab *tab = (InfoschemaVtab *)cursor->pVtab;
    const char *schema = tab->catalogSchema ? tab->catalogSchema : "main";
    char *sql;
    int rc;
    if (tab->schemaColumn == INFOSCHEMA_NO_SCHEMA_COLUMN) {
        return infoschemaFilter(cursor, idxNum, idxStr, argc, argv);
    }
    (void)idxNum;
    (void)idxStr;
    infoschemaReset(cur);
    if (argc) {
        int type = sqlite3_value_type(argv[0]);
        schema = "main";
        if (type != SQLITE_NULL) {
            if (type != SQLITE_TEXT) goto invalid;
            schema = (const char *)sqlite3_value_text(argv[0]);
            if (!schema) return SQLITE_NOMEM;
            if (memchr(schema, 0, (size_t)sqlite3_value_bytes(argv[0]))) goto invalid;
            if (!schema[strspn(schema, infoschemaWhitespace)]) schema = "main";
        }
    }

    if (tab->def == &infoschemaNamedDefs[INFOSCHEMA_STATS].def) {
        return infoschemaStatsFilter(cur, tab, schema);
    }
    sql = sqlite3_mprintf(tab->def->zSql, schema, schema);
    if (!sql) return SQLITE_NOMEM;
    rc = infoschemaScan(cur, tab->db, sql);
    sqlite3_free(sql);
    return rc;

invalid:
    sqlite3_free(tab->base.zErrMsg);
    tab->base.zErrMsg = sqlite3_mprintf("pragma_schema: expected a schema name as text or NULL");
    return tab->base.zErrMsg ? SQLITE_ERROR : SQLITE_NOMEM;
}

static int infoschemaCatalogColumn(sqlite3_vtab_cursor *cursor, sqlite3_context *ctx,
                                   int col) {
    InfoschemaVtab *tab = (InfoschemaVtab *)cursor->pVtab;
    InfoschemaCursor *cur = (InfoschemaCursor *)cursor;
    const char *option, *equals;
    if (tab->def != &infoschemaNamedDefs[INFOSCHEMA_COMPILE_OPTIONS].def) {
        return infoschemaColumn(cursor, ctx, col);
    }

    option = (const char *)sqlite3_column_text(cur->stmt, 0);
    if (!option) {
        sqlite3_result_error_nomem(ctx);
        return SQLITE_NOMEM;
    }
    equals = strchr(option, '=');
    if (col == 0) {
        sqlite3_result_text(ctx, option, equals ? (int)(equals - option) : -1,
                            SQLITE_TRANSIENT);
    } else {
        sqlite3_result_text(ctx, equals ? equals + 1 : "", -1, SQLITE_TRANSIENT);
    }
    return SQLITE_OK;
}

static const sqlite3_module infoschemaCatalogModule = {
    .iVersion = 1,
    .xCreate = infoschemaCatalogConnect,
    .xConnect = infoschemaCatalogConnect,
    .xBestIndex = infoschemaCatalogBestIndex,
    .xDisconnect = infoschemaDisconnect,
    .xDestroy = infoschemaDisconnect,
    .xOpen = infoschemaOpen,
    .xClose = infoschemaClose,
    .xFilter = infoschemaCatalogFilter,
    .xNext = infoschemaNext,
    .xEof = infoschemaEof,
    .xColumn = infoschemaCatalogColumn,
    .xRowid = infoschemaRowid
};

static int infoschemaFindAttachments(void *data, int count, char **values, char **columns) {
    InfoschemaAttachments *found = data;
    (void)count;
    (void)columns;
    if (found->saved && sqlite3_stricmp(values[1], found->saved) == 0) found->hasSaved = 1;
    if (sqlite3_stricmp(values[1], found->desired) == 0) found->hasDesired = 1;
    return 0;
}

static int infoschemaFoundView(void *data, int count, char **values, char **columns) {
    (void)count;
    (void)values;
    (void)columns;
    *(int *)data = 1;
    return 0;
}

static char *infoschemaNewViewSql(const char *prefix) {
    static const char digits[] = "0123456789abcdef";
    unsigned char random[16];
    char token[sizeof(random) * 2 + 1];
    size_t i;
    sqlite3_randomness(sizeof(random), random);
    for (i = 0; i < sizeof(random); ++i) {
        token[2 * i] = digits[random[i] >> 4];
        token[2 * i + 1] = digits[random[i] & 15];
    }
    token[sizeof(token) - 1] = '\0';
    return sqlite3_mprintf("CREATE VIEW \"%wmain_schema\" AS /* infoschema:%s */ "
                           "SELECT rowid, type, name, tbl_name, sql FROM _catalog "
                           "ORDER BY type, tbl_name, name", prefix, token);
}

static void infoschemaAppendViewsSql(sqlite3_str *sql, const char *name,
                                     const char *prefix, const char *mainViewSql) {
    static const struct {
        const char *name;
        const char *query;
    } views[] = {
        {"functions", "SELECT * FROM _functions ORDER BY builtin, name, narg"},
        {"modules", "SELECT name FROM _modules ORDER BY name"},
        {"collations", "SELECT * FROM _collations ORDER BY seq"},
        {"pragmas", "SELECT * FROM _pragmas ORDER BY name"},
        {"databases", "SELECT * FROM _databases ORDER BY seq"},
        {"compile_options", "SELECT * FROM _compile_options ORDER BY name"},
        {"tables", "SELECT name, sql FROM _tables ORDER BY name"},
        {"views", "SELECT name, sql FROM _views ORDER BY name"},
        {"indexes", "SELECT name, tbl_name, sql FROM _indexes ORDER BY tbl_name, name"},
        {"triggers", "SELECT name, sql FROM _triggers ORDER BY name"},
        {"stats", "SELECT name, value FROM _stats"},
    };
    size_t i;
    /* The schema stores the unqualified CREATE VIEW text used for ownership. */
    sqlite3_str_appendf(sql, "CREATE VIEW \"%w\".%s;", name,
                        mainViewSql + sizeof("CREATE VIEW ") - 1);
    for (i = 0; i < sizeof(views) / sizeof(*views); ++i) {
        sqlite3_str_appendf(sql, "CREATE VIEW \"%w\".\"%w%s\" AS %s;",
                            name, prefix, views[i].name, views[i].query);
    }
}

static char *infoschemaCreateSchemaSql(sqlite3 *db, const char *name,
                                      const char *prefix, const char *mainViewSql) {
    static const struct {
        const char *name;
        const char *arguments;
    } instances[] = {
        {"_catalog", ""},
        {"_modules", "(NULL, 'module_list')"},
        {"_collations", "(NULL, 'collation_list')"},
        {"_compile_options", "(NULL, 'compile_options')"},
        {"_functions", "(NULL, 'function_list')"},
        {"_pragmas", "(NULL, 'pragma_list')"},
        {"_tables", "(NULL, 'tables')"},
        {"_views", "(NULL, 'views')"},
        {"_indexes", "(NULL, 'indexes')"},
        {"_triggers", "(NULL, 'triggers')"},
        {"_databases", "(NULL, 'database_list')"},
        {"_stats", "(NULL, 'stats')"},
    };
    sqlite3_str *sql = sqlite3_str_new(db);
    size_t i;
    for (i = 0; i < sizeof(instances) / sizeof(*instances); ++i) {
        sqlite3_str_appendf(sql, "CREATE VIRTUAL TABLE \"%w\".%s USING pragma_schema%s;",
                            name, instances[i].name, instances[i].arguments);
    }
    infoschemaAppendViewsSql(sql, name, prefix, mainViewSql);
    return sqlite3_str_finish(sql);
}

#if defined(SQLITE_CORE) && defined(SQLITE_AMALGAMATION)
# define INFOSCHEMA_MEMORY_NAME "file::memory:?mode=memory&cache=private"
#else
# define INFOSCHEMA_MEMORY_NAME ":memory:"
#endif

static int infoschemaAttachMemory(sqlite3 *db, const char *sql, char **error) {
#if defined(SQLITE_CORE) && defined(SQLITE_AMALGAMATION)
    unsigned int flags = db->openFlags;
    int rc;
    /* Parse the private memory URI even if the caller disabled URI handling.
    ** Its mode makes the attachment writable on a native read-only main. */
    db->openFlags = flags | SQLITE_OPEN_URI;
    rc = sqlite3_exec(db, sql, 0, 0, error);
    db->openFlags = flags;
    return rc;
#else
    return sqlite3_exec(db, sql, 0, 0, error);
#endif
}

/* Keep the initial schema with the new attachment across caller rollbacks.
** ATTACH itself is connection-local and survives a rollback. Finish only the
** new private database's creation transaction, leaving the caller's other
** databases and savepoints under SQLite's normal transaction control. */
#if defined(SQLITE_CORE) && defined(SQLITE_AMALGAMATION)
static int infoschemaFinishNewAttachment(sqlite3 *db, const char *name, int rc) {
    int index = sqlite3FindDbName(db, name);
    if (index >= 2) {
        Btree *tree = db->aDb[index].pBt;
        if (rc == SQLITE_OK) rc = sqlite3BtreeCommit(tree);
        if (rc != SQLITE_OK) sqlite3BtreeRollback(tree, SQLITE_ABORT_ROLLBACK, 0);
    }
    return rc;
}
#endif

/* Execute on the calling handle. The caller owns any returned SQLite error string. */
static int infoschemaInitActivate(sqlite3 *db, const char *name,
                                  const char *prefix, char **error) {
    InfoschemaActivation *state = sqlite3_get_clientdata(db, infoschemaActivationKey);
    InfoschemaAttachments found;
    int owned = 0, rc;
    char *query = 0, *attach = 0, *create = 0, *cleanup = 0;
    char *nextName = 0, *viewSql = 0;
    char normalizedPrefix[sizeof("is_")];

    *error = 0;
    if (*name &&
        (!infoschemaIdentifier(name) || sqlite3_keyword_check(name, (int)strlen(name)) ||
         sqlite3_stricmp(name, "main") == 0 || sqlite3_stricmp(name, "temp") == 0)) {
        return infoschemaActivationError(error, "invalid information schema name");
    }
    if (*prefix && !infoschemaIdentifier(prefix)) {
        return infoschemaActivationError(error, "invalid information schema prefix");
    }
    if (!*name) name = infoschemaDefaultName;

    /* Use the native PRAGMA so a table named pragma_database_list cannot mask it. */
    found.saved = state ? state->name : 0;
    found.desired = name;
    found.hasSaved = found.hasDesired = 0;
    rc = sqlite3_exec(db, "PRAGMA database_list", infoschemaFindAttachments, &found, error);
    if (rc != SQLITE_OK) goto done;
    if (found.hasSaved) {
        query = sqlite3_mprintf("SELECT 1 FROM \"%w\".sqlite_schema WHERE type='view' AND CAST(sql AS BLOB)=CAST(%Q AS BLOB)",
                                state->name, state->viewSql);
        if (!query) {
            rc = SQLITE_NOMEM;
            goto done;
        }
        rc = sqlite3_exec(db, query, infoschemaFoundView, &owned, error);
        if (rc != SQLITE_OK || owned) goto done;
    }

    if (found.hasDesired) {
        rc = infoschemaActivationError(error, "information schema name is already in use");
        goto done;
    }
#if !defined(SQLITE_CORE) || !defined(SQLITE_AMALGAMATION)
    if (!sqlite3_get_autocommit(db)) {
        rc = infoschemaActivationError(error, "creating the attachment requires autocommit");
        goto done;
    }
#endif

    if (sqlite3_stricmp(prefix, "is__") == 0) {
        memcpy(normalizedPrefix, prefix, sizeof(normalizedPrefix) - 1);
        normalizedPrefix[sizeof(normalizedPrefix) - 1] = '\0';
        prefix = normalizedPrefix;
    }
    nextName = sqlite3_mprintf("%s", name);
    viewSql = infoschemaNewViewSql(prefix);
    attach = sqlite3_mprintf("ATTACH DATABASE '" INFOSCHEMA_MEMORY_NAME "' AS \"%w\"", name);
    cleanup = sqlite3_mprintf("DETACH DATABASE \"%w\"", name);
    if (viewSql) {
        create = infoschemaCreateSchemaSql(db, name, prefix, viewSql);
    }
    if (!nextName || !attach || !create || !cleanup) {
        rc = SQLITE_NOMEM;
        goto done;
    }
    if (!state) {
        state = sqlite3_malloc64(sizeof(*state));
        if (!state) {
            rc = SQLITE_NOMEM;
            goto done;
        }
        memset(state, 0, sizeof(*state));
        rc = sqlite3_set_clientdata(db, infoschemaActivationKey, state, infoschemaFreeActivation);
        if (rc != SQLITE_OK) goto done;
    }

    rc = infoschemaAttachMemory(db, attach, error);
    if (rc != SQLITE_OK) goto done;
    rc = sqlite3_exec(db, create, 0, 0, error);
#if defined(SQLITE_CORE) && defined(SQLITE_AMALGAMATION)
    if (!sqlite3_get_autocommit(db)) {
        rc = infoschemaFinishNewAttachment(db, name, rc);
    }
#endif
    if (rc != SQLITE_OK) {
        char *cleanupError = 0;
        if (sqlite3_exec(db, cleanup, 0, 0, &cleanupError) != SQLITE_OK) {
            char *message = sqlite3_mprintf("%s (could not detach %s: %s)",
                *error ? *error : sqlite3_errstr(rc), name,
                cleanupError ? cleanupError : sqlite3_errmsg(db));
            if (message) {
                sqlite3_free(*error);
                *error = message;
            }
        }
        sqlite3_free(cleanupError);
        goto done;
    }

    sqlite3_free(state->name);
    sqlite3_free(state->viewSql);
    state->name = nextName;
    state->viewSql = viewSql;
    nextName = viewSql = 0;

done:
    sqlite3_free(query);
    sqlite3_free(attach);
    sqlite3_free(create);
    sqlite3_free(cleanup);
    sqlite3_free(nextName);
    sqlite3_free(viewSql);
    return rc;
}

static void infoschemaActivateSql(sqlite3_context *ctx, int argc, sqlite3_value **argv) {
    const char *args[2] = {"", ""};
    char *error = 0;
    int i, rc;
    for (i = 0; i < argc; ++i) {
        if (sqlite3_value_type(argv[i]) != SQLITE_TEXT) {
            sqlite3_result_error(ctx, "isa: arguments must be TEXT", -1);
            return;
        }
        args[i] = (const char *)sqlite3_value_text(argv[i]);
        if (!args[i]) {
            sqlite3_result_error_nomem(ctx);
            return;
        }
        if (memchr(args[i], 0, (size_t)sqlite3_value_bytes(argv[i]))) {
            sqlite3_result_error(ctx, "isa: identifier contains an embedded NUL", -1);
            return;
        }
    }
    rc = infoschemaInitActivate(sqlite3_context_db_handle(ctx), args[0], args[1], &error);
    if (rc == SQLITE_OK) {
        sqlite3_result_int(ctx, SQLITE_OK);
    } else if (rc == SQLITE_NOMEM) {
        sqlite3_result_error_nomem(ctx);
    } else {
        sqlite3_result_error(ctx, error ? error : sqlite3_errstr(rc), -1);
        sqlite3_result_error_code(ctx, rc);
    }
    sqlite3_free(error);
}

#ifndef SQLITE_OMIT_INFOSCHEMA_AUTOACTIVATE
static int infoschemaOmitAutoactivation(void) {
#ifdef _WIN32
    wchar_t value[2];
    return GetEnvironmentVariableW(L"OMIT_INFOSCHEMA_AUTOACTIVATE", value, 2) != 0;
#else
    const char *value = getenv("OMIT_INFOSCHEMA_AUTOACTIVATE");
    return value && *value;
#endif
}
#endif

/* Register each definition on this connection and preserve the first failure. */
static int infoschemaInit(sqlite3 *db) {
    size_t i;
    int argc, rc;
    for (i = 0; i < sizeof(infoschemaDefs) / sizeof(infoschemaDefs[0]); ++i) {
        const InfoschemaDef *def = &infoschemaDefs[i];
        rc = sqlite3_create_module(db, def->zName, &infoschemaModule, (void *)def);
        if (rc != SQLITE_OK) return rc;
    }
    rc = sqlite3_create_module(db, infoschemaCatalogDef.zName, &infoschemaCatalogModule,
                               (void *)&infoschemaCatalogDef);
    if (rc != SQLITE_OK) return rc;
    for (argc = 0; argc <= 2; ++argc) {
        rc = sqlite3_create_function_v2(db, "isa", argc, SQLITE_UTF8 | SQLITE_DIRECTONLY,
                                           0, infoschemaActivateSql, 0, 0, 0);
        if (rc != SQLITE_OK) return rc;
    }
#ifndef SQLITE_OMIT_INFOSCHEMA_AUTOACTIVATE
    if (!infoschemaOmitAutoactivation()) {
        char *error = 0;
        rc = infoschemaInitActivate(db, "", "", &error);
        sqlite3_free(error);
        return rc;
    }
#endif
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
