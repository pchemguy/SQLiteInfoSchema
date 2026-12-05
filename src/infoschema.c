/*
** Read-only catalog, inventory and statistics queries for SQLite.
*/


/************** Begin  candidate infoschema.h ******************************************/
#ifndef INFOSCHEMA_H
#define INFOSCHEMA_H

#include "sqlite3.h"

#ifndef SQLITE_CORE
# include "sqlite3ext.h"
  SQLITE_EXTENSION_INIT1
#endif

#ifndef SQLITE_OMIT_INFOSCHEMA_AUTOACTIVATE
# ifdef _WIN32
#  include <windows.h>
# endif
#endif

#if defined(SQLITE_CORE) && defined(SQLITE_AMALGAMATION)
# define INFOSCHEMA_MEMORY_NAME "file::memory:?mode=memory&cache=private"
#else
# define INFOSCHEMA_MEMORY_NAME ":memory:"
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
    char companionToken[33];
} InfoschemaVtab;

typedef struct {
    sqlite3_vtab_cursor base;
    sqlite3_stmt *stmt;
    char *schema;
    char *table;
    sqlite3_int64 rowid;
    int eof;
} InfoschemaCursor;

typedef struct {
    char *name;
    char *viewSql;
    char token[33];
    const char *creatingName;
    const char *creatingToken;
} InfoschemaActivation;

typedef struct {
    const char *saved;
    const char *desired;
    int hasSaved;
    int hasDesired;
} InfoschemaAttachments;

static const char infoschemaActivationKey[] = "SQLiteInfoSchema.activation";
static const char infoschemaDefaultName[] = "information_schema";
static const char infoschemaWhitespace[] = " \t\r\n\f\v";
static const char infoschemaHexDigits[] = "0123456789abcdef";

static const char infoschemaConfigSql[] =
    "CREATE TABLE \"%w\".\"~config\"("
    "property TEXT PRIMARY KEY ON CONFLICT REPLACE,"
    "value ANY NOT NULL"
    ") STRICT;"
    "INSERT INTO \"%w\".\"~config\"(property,value) VALUES ('hide_system',1);";

static const char infoschemaShowSystemSql[] =
    "(SELECT value FROM \"%w\".\"~config\" WHERE property='hide_system') IN (0, '0') OR ";

static const InfoschemaDef infoschemaCatalogDef = {
    "infoschema_helper",
    "CREATE TABLE x(rowid INTEGER,type TEXT,name TEXT,tbl_name TEXT,sql TEXT,schema TEXT HIDDEN)",
    "SELECT rowid, type, name, tbl_name, sql, %Q "
    "FROM \"%w\".sqlite_schema ORDER BY type, tbl_name, name"
};

enum {
    INFOSCHEMA_COMPILE_OPTIONS, INFOSCHEMA_STATS, INFOSCHEMA_TABLE_XINFO,
    INFOSCHEMA_TABLES_COLUMNS, INFOSCHEMA_VIEWS_COLUMNS
};
#define PRAGMA_COLUMNS -1

#define INFOSCHEMA_COLUMNS_DECL(owner) \
    "CREATE TABLE x(" owner " TEXT,cid INTEGER,name TEXT,type TEXT,\"notnull\" INTEGER," \
    "dflt_value TEXT,pk INTEGER,hidden INTEGER,schema TEXT HIDDEN)"

#define INFOSCHEMA_COLUMNS_QUERY(listing) \
    "WITH target(schema) AS (VALUES(%Q))" \
    " SELECT r.name,c.cid,c.name,c.type,c.\"notnull\",c.dflt_value,c.pk,c.hidden,target.schema" \
    " FROM target JOIN \"%w\".\"" listing "\"(target.schema) AS r" \
    " JOIN \"%w\".\"~table_xinfo\"(target.schema,r.name) AS c"

static const struct {
    InfoschemaDef def;
    int schemaColumn;
} infoschemaNamedDefs[] = {
    [INFOSCHEMA_COMPILE_OPTIONS] = {
        {"compile_options", "CREATE TABLE x(name,value)", "PRAGMA compile_options"},
        PRAGMA_COLUMNS},
    [INFOSCHEMA_STATS] = {
        {"stats", "CREATE TABLE x(name,value,schema TEXT HIDDEN)", 0},
        2},
    [INFOSCHEMA_TABLE_XINFO] = {
        {"table_xinfo",
         "CREATE TABLE x(cid INTEGER,name TEXT,type TEXT,\"notnull\" INTEGER,"
         "dflt_value TEXT,pk INTEGER,hidden INTEGER,schema TEXT HIDDEN,\"table\" TEXT HIDDEN)",
         "PRAGMA \"%w\".table_xinfo(%Q)"},
        7},
    [INFOSCHEMA_TABLES_COLUMNS] = {
        {"tables_columns", INFOSCHEMA_COLUMNS_DECL("table_name"), INFOSCHEMA_COLUMNS_QUERY("~tables")},
        8},
    [INFOSCHEMA_VIEWS_COLUMNS] = {
        {"views_columns", INFOSCHEMA_COLUMNS_DECL("view_name"), INFOSCHEMA_COLUMNS_QUERY("~views")},
        8},
    {{"module_list", "CREATE TABLE x(name TEXT)", "PRAGMA module_list"},
     PRAGMA_COLUMNS},
    {{"collation_list", "CREATE TABLE x(seq,name)", "PRAGMA collation_list"},
     PRAGMA_COLUMNS},
    {{"function_list", "CREATE TABLE x(name,builtin,type,enc,narg,flags)", "PRAGMA function_list"},
     PRAGMA_COLUMNS},
    {{"pragma_list", "CREATE TABLE x(name)", "PRAGMA pragma_list"},
     PRAGMA_COLUMNS},
    {{"database_list", "CREATE TABLE x(seq,name,file)", "PRAGMA database_list"},
     PRAGMA_COLUMNS},
    {{"tables", "CREATE TABLE x(name TEXT,sql TEXT,schema TEXT HIDDEN)",
      "SELECT name,sql,%Q FROM \"%w\".sqlite_schema "
      "WHERE type='table' AND (%sname NOT GLOB 'sqlite_*') ORDER BY name"}, 2},
    {{"views", "CREATE TABLE x(name TEXT,sql TEXT,schema TEXT HIDDEN)",
      "SELECT name,sql,%Q FROM \"%w\".sqlite_schema WHERE type='view' ORDER BY name"}, 2},
    {{"indexes", "CREATE TABLE x(name TEXT,tbl_name TEXT,sql TEXT,schema TEXT HIDDEN)",
      "SELECT name,tbl_name,sql,%Q FROM \"%w\".sqlite_schema "
      "WHERE type='index' AND (%sname NOT GLOB 'sqlite_*') ORDER BY tbl_name,name"}, 3},
    {{"triggers", "CREATE TABLE x(name TEXT,sql TEXT,schema TEXT HIDDEN)",
      "SELECT name,sql,%Q FROM \"%w\".sqlite_schema WHERE type='trigger' ORDER BY name"}, 2},
};

#undef INFOSCHEMA_COLUMNS_DECL
#undef INFOSCHEMA_COLUMNS_QUERY

static const char infoschemaRelationDecl[] =
    "CREATE TABLE x(name TEXT,type TEXT,ncol INTEGER,wr INTEGER,strict INTEGER,"
    "sql TEXT,schema TEXT HIDDEN)";

#define INFOSCHEMA_RELATION_QUERY(kind, filter, order) \
    "WITH target(schema) AS (VALUES(%Q))" \
    " SELECT p.name,p.type,p.ncol,p.wr,p.strict,s.sql,target.schema" \
    " FROM target, \"%w\".pragma_table_list() AS p" \
    " JOIN \"%w\".sqlite_schema AS s ON (s.type,s.name)=('" kind "',p.name)" \
    " WHERE p.schema=target.schema COLLATE NOCASE" filter " ORDER BY " order

static const InfoschemaDef infoschemaCompanionTablesDef = {
    "tables", infoschemaRelationDecl,
    INFOSCHEMA_RELATION_QUERY("table", " AND (%sp.name NOT GLOB 'sqlite_*')", "p.type,p.name")
};

static const InfoschemaDef infoschemaCompanionViewsDef = {
    "views", infoschemaRelationDecl, INFOSCHEMA_RELATION_QUERY("view", "", "p.name")
};

#undef INFOSCHEMA_RELATION_QUERY

static const char infoschemaStatsStandaloneCatalog[] =
    "catalog(tables,views,indexes,triggers) AS ("
    " SELECT count(iif(type='table' AND name NOT GLOB 'sqlite_*', 1)),"
    "        count(iif(type='view', 1)),"
    "        count(iif(type='index' AND name NOT GLOB 'sqlite_*', 1)),"
    "        count(iif(type='trigger', 1))"
    " FROM \"%w\".sqlite_schema"
    "), ";

static const char infoschemaStatsMeasurements[] =
    "measurements(position,name,value) AS (VALUES"
    " (1,'sqlite_version',sqlite_version()),"
    " (2,'source_id',sqlite_source_id()),"
    " (3,'schema_version',?2),"
    " (4,'application_id',?3),"
    " (5,'user_version',?4),"
    " (6,'journal_mode',(SELECT journal_mode FROM pragma_journal_mode(?1))),"
    " (7,'databases',(SELECT count(*) FROM pragma_database_list)),"
    " (8,'functions_distinct',(SELECT count(DISTINCT name) FROM pragma_function_list)),"
    " (9,'collations',(SELECT count(*) FROM pragma_collation_list)),"
    " (10,'modules',(SELECT count(*) FROM pragma_module_list WHERE name NOT GLOB 'pragma_*')),"
    " (11,'pragmas',?5),"
    " (12,'compile_options',?6)"
    ") SELECT name,+value AS value,?1 FROM (SELECT * FROM measurements";

static const char *const infoschemaStatsCatalogKeys[] = {
    "tables", "views", "indexes", "triggers"
};

static const char *const infoschemaStatsHeaderPragmas[] = {
    "schema_version", "application_id", "user_version"
};

static const struct {
    const char *sql;
    int parameter;
} infoschemaStatsInventoryPragmas[] = {
    {"PRAGMA pragma_list", 5},
    {"PRAGMA compile_options", 6}
};

static const char infoschemaMainViewSql[] =
    "CREATE VIEW \"%wmain_schema\" AS /* infoschema:%s */ "
    "SELECT rowid, type, name, tbl_name, sql FROM \"~catalog\" "
    "ORDER BY type, tbl_name, name";

static const struct {
    const char *name;
    const char *query;
} infoschemaViews[] = {
    {"functions", "SELECT * FROM \"~functions\" ORDER BY builtin, name, narg"},
    {"modules", "SELECT name FROM \"~modules\" WHERE name NOT GLOB 'pragma_*' ORDER BY name"},
    {"collations", "SELECT * FROM \"~collations\" ORDER BY seq"},
    {"pragmas", "SELECT * FROM \"~pragmas\" ORDER BY name"},
    {"databases", "SELECT * FROM \"~databases\" ORDER BY seq"},
    {"compile_options", "SELECT * FROM \"~compile_options\" ORDER BY name"},
    {"tables", "SELECT name, type, ncol, wr, strict, sql FROM \"~tables\" ORDER BY name"},
    {"views", "SELECT name, type, ncol, wr, strict, sql FROM \"~views\" ORDER BY name"},
    {"tables_columns", "SELECT * FROM \"~tables_columns\"('main')"},
    {"views_columns", "SELECT * FROM \"~views_columns\"('main')"},
    {"indexes", "SELECT name, tbl_name, sql FROM \"~indexes\" ORDER BY tbl_name, name"},
    {"triggers", "SELECT name, sql FROM \"~triggers\" ORDER BY name"},
    {"stats", "SELECT name, value FROM \"~stats\""},
};

static const struct {
    const char *name;
    const char *source;
} infoschemaInstances[] = {
    {"~catalog", 0},
    {"~modules", "module_list"},
    {"~collations", "collation_list"},
    {"~compile_options", "compile_options"},
    {"~functions", "function_list"},
    {"~pragmas", "pragma_list"},
    {"~tables", "tables"},
    {"~views", "views"},
    {"~indexes", "indexes"},
    {"~triggers", "triggers"},
    {"~databases", "database_list"},
    {"~stats", "stats"},
    {"~table_xinfo", "table_xinfo"},
    {"~tables_columns", "tables_columns"},
    {"~views_columns", "views_columns"},
};

/* Catalog virtual table callbacks. */
static int infoschemaCatalogConnect(sqlite3 *db, void *aux, int argc,
                                    const char *const *argv, sqlite3_vtab **out,
                                    char **error);
static int infoschemaCatalogBestIndex(sqlite3_vtab *tab, sqlite3_index_info *plan);
static int infoschemaDisconnect(sqlite3_vtab *tab);
static int infoschemaOpen(sqlite3_vtab *tab, sqlite3_vtab_cursor **out);
static int infoschemaClose(sqlite3_vtab_cursor *cursor);
static int infoschemaCatalogFilter(sqlite3_vtab_cursor *cursor, int idxNum,
                                   const char *idxStr, int argc, sqlite3_value **argv);
static int infoschemaNext(sqlite3_vtab_cursor *cursor);
static int infoschemaEof(sqlite3_vtab_cursor *cursor);
static int infoschemaCatalogColumn(sqlite3_vtab_cursor *cursor, sqlite3_context *ctx,
                                   int col);
static int infoschemaRowid(sqlite3_vtab_cursor *cursor, sqlite3_int64 *rowid);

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

#endif /* INFOSCHEMA_H */
/************** End of candidate infoschema.h ******************************************/
/* #include "infoschema.h" */


#include <stdlib.h>
#include <string.h>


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
    sqlite3_free(cur->schema);
    sqlite3_free(cur->table);
    cur->stmt = 0;
    cur->schema = 0;
    cur->table = 0;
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


static int isAlphaUnderscore(unsigned char c) {
    return c == '_' || (c >= 'A' && c <= 'Z') || (c >= 'a' && c <= 'z');
}


static int isAlnumUnderscore(const char *text) {
    const unsigned char *p = (const unsigned char *)text;
    if (!isAlphaUnderscore(*p)) return 0;
    for (++p; *p; ++p) {
        if (!isAlphaUnderscore(*p) && (*p < '0' || *p > '9')) {
            return 0;
        }
    }
    return 1;
}


static int infoschemaParseCatalogName(const char *arg, char **schema) {
    size_t len;
    char quote, close;
    *schema = 0;
    arg += strspn(arg, infoschemaWhitespace);
    len = strlen(arg);
    while (len && strchr(infoschemaWhitespace, arg[len - 1])) --len;
    if (!len) return SQLITE_OK;

    quote = *arg;
    if (quote == '\'' || quote == '"' || quote == '`' || quote == '[') {
        close = quote == '[' ? ']' : quote;
        if (len < 2 || arg[len - 1] != close) return SQLITE_ERROR;
        ++arg;
        len -= 2;
        if (strspn(arg, infoschemaWhitespace) == len) return SQLITE_OK;
    } else if (len == 4 && sqlite3_strnicmp(arg, "NULL", 4) == 0) {
        return SQLITE_OK;
    }

    *schema = sqlite3_mprintf("%.*s", (int)len, arg);
    if (!*schema) return SQLITE_NOMEM;
    if (isAlnumUnderscore(*schema)) return SQLITE_OK;
    sqlite3_free(*schema);
    *schema = 0;
    return SQLITE_ERROR;
}


static int infoschemaCatalogError(char **error, const char *message) {
    *error = sqlite3_mprintf("%s: %s", infoschemaCatalogDef.zName, message);
    return *error ? SQLITE_ERROR : SQLITE_NOMEM;
}


static int infoschemaIsRelationColumns(const InfoschemaDef *def) {
    return def == &infoschemaNamedDefs[INFOSCHEMA_TABLES_COLUMNS].def ||
           def == &infoschemaNamedDefs[INFOSCHEMA_VIEWS_COLUMNS].def;
}


static int infoschemaUsesCompanion(const char *source) {
    return strcmp(source, "tables") == 0 || strcmp(source, "views") == 0 ||
           strcmp(source, "indexes") == 0 || strcmp(source, "stats") == 0 ||
           strcmp(source, "tables_columns") == 0 || strcmp(source, "views_columns") == 0;
}


/* The helpers that read other companion tables carry its attachment token. */
static const char *infoschemaConnectToken(sqlite3 *db, const char *schema, const char *arg) {
    const InfoschemaActivation *state = sqlite3_get_clientdata(db, infoschemaActivationKey);
    const char *name, *token;
    size_t len;
    if (!state) return 0;
    if (state->creatingName && sqlite3_stricmp(state->creatingName, schema) == 0) {
        name = state->creatingName;
        token = state->creatingToken;
    } else {
        name = state->name;
        token = state->token;
    }
    if (!name || sqlite3_stricmp(name, schema) != 0) return 0;
    len = strlen(token);
    if (!len || strlen(arg) != len + 2 || arg[0] != '\'' || arg[len + 1] != '\'' ||
        memcmp(arg + 1, token, len) != 0) return 0;
    return token;
}


static int infoschemaCatalogConnect(sqlite3 *db, void *aux, int argc,
                                    const char *const *argv, sqlite3_vtab **out,
                                    char **error) {
    const InfoschemaDef *def = aux;
    const char *token = argc == 6 ? infoschemaConnectToken(db, argv[1], argv[5]) : 0;
    char *schema = 0;
    int schemaColumn = 5; /* Hidden schema follows the five visible catalog columns. */
    int rc;
    *out = 0;
    if (argc > 5 && !token) {
        return infoschemaCatalogError(error, "expected a schema name and optional catalog or inventory source");
    }
    if (argc >= 5) {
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
        if (!token && infoschemaIsRelationColumns(def)) {
            return infoschemaCatalogError(error, "column listings require the active companion");
        }
        if (token) {
            if (!infoschemaUsesCompanion(def->zName) ||
                argv[2][0] != '~' || strcmp(argv[2] + 1, def->zName) != 0) {
                return infoschemaCatalogError(error, "unexpected companion token");
            }
            if (strcmp(def->zName, "tables") == 0) {
                def = &infoschemaCompanionTablesDef;
                schemaColumn = 6;
            } else if (strcmp(def->zName, "views") == 0) {
                def = &infoschemaCompanionViewsDef;
                schemaColumn = 6;
            }
        }
        if (def == &infoschemaCatalogDef) {
            return infoschemaCatalogError(error, "expected tables, views, indexes, triggers, stats, "
                "module_list, collation_list, compile_options, function_list, pragma_list, "
                "database_list or table_xinfo");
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
        if (token) memcpy(tab->companionToken, token, sizeof(tab->companionToken));
        if (schemaColumn != PRAGMA_COLUMNS) {
            tab->catalogSchema = schema;
            schema = 0;
        }
    }
    sqlite3_free(schema);
    return rc;
}


static int infoschemaTableXinfoBestIndex(int schemaColumn, sqlite3_index_info *plan) {
    int selected[2] = {-1, -1};
    int supplied[2] = {0, 0};
    int i, arg, argvIndex = 0;
    for (i = 0; i < plan->nConstraint; ++i) {
        const struct sqlite3_index_constraint *constraint = &plan->aConstraint[i];
        arg = constraint->iColumn - schemaColumn;
        if (arg < 0 || arg >= 2 || constraint->op != SQLITE_INDEX_CONSTRAINT_EQ) continue;
        supplied[arg] = 1;
        if (constraint->usable && selected[arg] < 0) selected[arg] = i;
    }
    /* Wait until both supplied inputs of a correlated call can be evaluated. */
    for (arg = 0; arg < 2; ++arg) {
        if (supplied[arg] && selected[arg] < 0) return SQLITE_CONSTRAINT;
    }
    plan->idxNum = selected[0] >= 0; /* Number of schema arguments before the table argument. */
    for (arg = 0; arg < 2; ++arg) {
        if (selected[arg] < 0) continue;
        plan->aConstraintUsage[selected[arg]].argvIndex = ++argvIndex;
        plan->aConstraintUsage[selected[arg]].omit = 1;
    }
    return SQLITE_OK;
}


static int infoschemaCatalogBestIndex(sqlite3_vtab *tab, sqlite3_index_info *plan) {
    InfoschemaVtab *vtab = (InfoschemaVtab *)tab;
    int schemaColumn = vtab->schemaColumn;
    int i, hasSchemaArgument = 0;
    if (schemaColumn == PRAGMA_COLUMNS) {
        return infoschemaBestIndex(tab, plan);
    }
    if (vtab->def == &infoschemaNamedDefs[INFOSCHEMA_TABLE_XINFO].def) {
        return infoschemaTableXinfoBestIndex(schemaColumn, plan);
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


static int infoschemaStatsInventoryCount(sqlite3 *db, const char *sql,
                                        sqlite3_int64 *count) {
    sqlite3_stmt *stmt = 0;
    int rc = sqlite3_prepare_v2(db, sql, -1, &stmt, 0);
    if (rc != SQLITE_OK) return rc;
    *count = 0;
    while ((rc = sqlite3_step(stmt)) == SQLITE_ROW) {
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
                                 const char *schema, const InfoschemaActivation *companion) {
    sqlite3_int64 count;
    sqlite3_str *query = sqlite3_str_new(tab->db);
    char *sql;
    int rc;
    size_t i;
    sqlite3_str_appendall(query, "WITH ");
    if (!companion) sqlite3_str_appendf(query, infoschemaStatsStandaloneCatalog, schema);
    sqlite3_str_appendall(query, infoschemaStatsMeasurements);
    for (i = 0; i < sizeof(infoschemaStatsCatalogKeys) / sizeof(*infoschemaStatsCatalogKeys); ++i) {
        const char *key = infoschemaStatsCatalogKeys[i];
        int position = 13 + (int)i;
        if (companion) {
            sqlite3_str_appendf(query, " UNION ALL SELECT %d,%Q,count(*) FROM \"%w\".\"~%w\"(?1)",
                                position, key, companion->name, key);
        } else {
            sqlite3_str_appendf(query, " UNION ALL SELECT %d,%Q,%s FROM catalog",
                                position, key, key);
        }
    }
    sqlite3_str_appendall(query, ") ORDER BY position");
    sql = sqlite3_str_finish(query);
    if (!sql) return SQLITE_NOMEM;

    rc = sqlite3_prepare_v2(tab->db, sql, -1, &cur->stmt, 0);
    sqlite3_free(sql);
    if (rc == SQLITE_OK) rc = sqlite3_bind_text(cur->stmt, 1, schema, -1, SQLITE_TRANSIENT);
    for (i = 0; rc == SQLITE_OK &&
         i < sizeof(infoschemaStatsHeaderPragmas) / sizeof(*infoschemaStatsHeaderPragmas); ++i) {
        rc = infoschemaStatsBindHeader(tab->db, cur->stmt, (int)i + 2, schema,
                                       infoschemaStatsHeaderPragmas[i]);
    }
    for (i = 0; rc == SQLITE_OK &&
         i < sizeof(infoschemaStatsInventoryPragmas) / sizeof(*infoschemaStatsInventoryPragmas); ++i) {
        rc = infoschemaStatsInventoryCount(tab->db, infoschemaStatsInventoryPragmas[i].sql,
                                          &count);
        if (rc == SQLITE_OK) {
            rc = sqlite3_bind_int64(cur->stmt, infoschemaStatsInventoryPragmas[i].parameter, count);
        }
    }
    if (rc != SQLITE_OK) {
        infoschemaReset(cur);
        return rc;
    }
    return infoschemaNext(&cur->base);
}


static int infoschemaTableXinfoFilter(InfoschemaCursor *cur, InfoschemaVtab *tab,
                                      const char *schema, sqlite3_value *value) {
    const char *table = 0;
    char *sql;
    int rc, type = value ? sqlite3_value_type(value) : SQLITE_NULL;
    if (type != SQLITE_NULL) {
        if (type != SQLITE_TEXT) goto invalid;
        table = (const char *)sqlite3_value_text(value);
        if (!table) return SQLITE_NOMEM;
        if (memchr(table, 0, (size_t)sqlite3_value_bytes(value))) goto invalid;
    }
    if (!table || !table[strspn(table, infoschemaWhitespace)]) table = "sqlite_schema";

    sql = sqlite3_mprintf(tab->def->zSql, schema, table);
    if (!sql) return SQLITE_NOMEM;
    rc = infoschemaScan(cur, tab->db, sql);
    sqlite3_free(sql);
    if (rc != SQLITE_OK || cur->eof) return rc;

    cur->schema = sqlite3_mprintf("%s", schema);
    cur->table = sqlite3_mprintf("%s", table);
    if (cur->schema && cur->table) return SQLITE_OK;
    infoschemaReset(cur);
    return SQLITE_NOMEM;

invalid:
    sqlite3_free(tab->base.zErrMsg);
    return infoschemaCatalogError(&tab->base.zErrMsg, "table_xinfo: expected a table name as text or NULL");
}


static int infoschemaCatalogFilter(sqlite3_vtab_cursor *cursor, int idxNum,
                                   const char *idxStr, int argc, sqlite3_value **argv) {
    InfoschemaCursor *cur = (InfoschemaCursor *)cursor;
    InfoschemaVtab *tab = (InfoschemaVtab *)cursor->pVtab;
    const char *schema = tab->catalogSchema ? tab->catalogSchema : "main";
    const InfoschemaActivation *companion = 0;
    char *sql;
    int tableXinfo = tab->def == &infoschemaNamedDefs[INFOSCHEMA_TABLE_XINFO].def;
    int schemaArgs = tableXinfo ? idxNum : argc;
    int rc;
    if (tab->schemaColumn == PRAGMA_COLUMNS) {
        return infoschemaFilter(cursor, idxNum, idxStr, argc, argv);
    }
    (void)idxStr;
    infoschemaReset(cur);
    if (schemaArgs) {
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

    if (tableXinfo) {
        sqlite3_value *table = argc > schemaArgs ? argv[schemaArgs] : 0;
        return infoschemaTableXinfoFilter(cur, tab, schema, table);
    }
    if (*tab->companionToken) {
        const InfoschemaActivation *state = sqlite3_get_clientdata(tab->db, infoschemaActivationKey);
        if (state && strcmp(tab->companionToken, state->token) == 0) companion = state;
    }
    if (tab->def == &infoschemaNamedDefs[INFOSCHEMA_STATS].def) {
        return infoschemaStatsFilter(cur, tab, schema, companion);
    }
    if (infoschemaIsRelationColumns(tab->def)) {
        if (!companion) return SQLITE_ERROR;
        sql = sqlite3_mprintf(tab->def->zSql, schema, companion->name, companion->name);
    } else if (tab->def == &infoschemaCompanionViewsDef) {
        if (!companion) return SQLITE_ERROR;
        sql = sqlite3_mprintf(tab->def->zSql, schema, companion->name, schema);
    } else {
        char *showSystem = 0;
        int companionTables = tab->def == &infoschemaCompanionTablesDef;
        if (companionTables && !companion) return SQLITE_ERROR;
        if (companion) {
            showSystem = sqlite3_mprintf(infoschemaShowSystemSql, companion->name);
            if (!showSystem) return SQLITE_NOMEM;
        }
        if (companionTables) {
            sql = sqlite3_mprintf(tab->def->zSql, schema, companion->name, schema, showSystem);
        } else {
            sql = sqlite3_mprintf(tab->def->zSql, schema, schema, showSystem ? showSystem : "");
        }
        sqlite3_free(showSystem);
    }
    if (!sql) return SQLITE_NOMEM;
    rc = infoschemaScan(cur, tab->db, sql);
    sqlite3_free(sql);
    return rc;

invalid:
    sqlite3_free(tab->base.zErrMsg);
    tab->base.zErrMsg = sqlite3_mprintf("%s: expected a schema name as text or NULL",
                                      infoschemaCatalogDef.zName);
    return tab->base.zErrMsg ? SQLITE_ERROR : SQLITE_NOMEM;
}


static int infoschemaCatalogColumn(sqlite3_vtab_cursor *cursor, sqlite3_context *ctx,
                                   int col) {
    InfoschemaVtab *tab = (InfoschemaVtab *)cursor->pVtab;
    InfoschemaCursor *cur = (InfoschemaCursor *)cursor;
    const char *option, *equals;
    if (tab->def == &infoschemaNamedDefs[INFOSCHEMA_TABLE_XINFO].def && col >= tab->schemaColumn) {
        const char *input = col == tab->schemaColumn ? cur->schema : cur->table;
        sqlite3_result_text(ctx, input, -1, SQLITE_TRANSIENT);
        return SQLITE_OK;
    }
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


static void infoschemaNewToken(char *token) {
    unsigned char random[16];
    size_t i;
    sqlite3_randomness(sizeof(random), random);
    for (i = 0; i < sizeof(random); ++i) {
        token[2 * i] = infoschemaHexDigits[random[i] >> 4];
        token[2 * i + 1] = infoschemaHexDigits[random[i] & 15];
    }
    token[sizeof(random) * 2] = '\0';
}


static void infoschemaAppendViewsSql(sqlite3_str *sql, const char *name,
                                     const char *prefix, const char *mainViewSql) {
    size_t i;
    /* The schema stores the unqualified CREATE VIEW text used for ownership. */
    sqlite3_str_appendf(sql, "CREATE VIEW \"%w\".%s;", name,
                        mainViewSql + sizeof("CREATE VIEW ") - 1);
    for (i = 0; i < sizeof(infoschemaViews) / sizeof(*infoschemaViews); ++i) {
        sqlite3_str_appendf(sql, "CREATE VIEW \"%w\".\"%w%s\" AS %s;",
                            name, prefix, infoschemaViews[i].name, infoschemaViews[i].query);
    }
}


static char *infoschemaCreateSchemaSql(sqlite3 *db, const char *name,
                                      const char *prefix, const char *mainViewSql,
                                      const char *token) {
    sqlite3_str *sql = sqlite3_str_new(db);
    size_t i;
    sqlite3_str_appendf(sql, infoschemaConfigSql, name, name);
    for (i = 0; i < sizeof(infoschemaInstances) / sizeof(*infoschemaInstances); ++i) {
        sqlite3_str_appendf(sql, "CREATE VIRTUAL TABLE \"%w\".\"%w\" USING %s",
                            name, infoschemaInstances[i].name, infoschemaCatalogDef.zName);
        if (infoschemaInstances[i].source) {
            sqlite3_str_appendf(sql, "(NULL, %Q", infoschemaInstances[i].source);
            if (infoschemaUsesCompanion(infoschemaInstances[i].source)) {
                sqlite3_str_appendf(sql, ", %Q", token);
            }
            sqlite3_str_appendchar(sql, 1, ')');
        }
        sqlite3_str_appendchar(sql, 1, ';');
    }
    infoschemaAppendViewsSql(sql, name, prefix, mainViewSql);
    return sqlite3_str_finish(sql);
}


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
    char token[sizeof(state->token)];

    *error = 0;
    if (*name &&
        (!isAlnumUnderscore(name) || sqlite3_keyword_check(name, (int)strlen(name)) ||
         sqlite3_stricmp(name, "main") == 0 || sqlite3_stricmp(name, "temp") == 0)) {
        return infoschemaActivationError(error, "invalid information schema name");
    }
    if (*prefix && !isAlnumUnderscore(prefix)) {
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

    nextName = sqlite3_mprintf("%s", name);
    infoschemaNewToken(token);
    viewSql = sqlite3_mprintf(infoschemaMainViewSql, prefix, token);
    attach = sqlite3_mprintf("ATTACH DATABASE '" INFOSCHEMA_MEMORY_NAME "' AS \"%w\"", name);
    cleanup = sqlite3_mprintf("DETACH DATABASE \"%w\"", name);
    if (viewSql) {
        create = infoschemaCreateSchemaSql(db, name, prefix, viewSql, token);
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
    state->creatingName = nextName;
    state->creatingToken = token;
    rc = sqlite3_exec(db, create, 0, 0, error);
    state->creatingName = 0;
    state->creatingToken = 0;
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
    memcpy(state->token, token, sizeof(token));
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


/* Register the module and activation function on this connection. */
static int infoschemaInit(sqlite3 *db) {
    int argc, rc;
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
