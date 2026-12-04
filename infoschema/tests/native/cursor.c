/* Observe re-filtering the same virtual cursor; SQL clients cannot force it. */
#include <assert.h>
#include <string.h>
#include "sqlite3.h"

static int check_restart;
static int restart_observed;


static int observe_prepare(sqlite3 *db, const char *sql, int n,
                           sqlite3_stmt **stmt, const char **tail) {
    if (check_restart) {
        sqlite3_stmt *live = 0;
        while ((live = sqlite3_next_stmt(db, live)) != 0) {
            assert(strcmp(sqlite3_sql(live), sql) != 0);
        }
        restart_observed++;
    }
    return sqlite3_prepare_v2(db, sql, n, stmt, tail);
}


#define SQLITE_CORE 1
#define sqlite3InfoschemaInit testInfoschemaInit
#define sqlite3_prepare_v2 observe_prepare
#include "infoschema.c"
#undef sqlite3_prepare_v2


int main(void) {
    sqlite3 *db = 0;
    InfoschemaVtab tab = {0};
    sqlite3_vtab_cursor *first = 0, *second = 0;
    sqlite3_int64 id = 0;
    size_t i;
    assert(sqlite3_open(":memory:", &db) == SQLITE_OK);
    tab.db = db;
    for (i = 0; i < sizeof(infoschemaNamedDefs) / sizeof(infoschemaNamedDefs[0]); ++i) {
        if (strcmp(infoschemaNamedDefs[i].def.zName, "function_list") == 0) {
            tab.def = &infoschemaNamedDefs[i].def;
            tab.schemaColumn = infoschemaNamedDefs[i].schemaColumn;
            break;
        }
    }
    assert(tab.def != 0);
    assert(infoschemaOpen(&tab.base, &first) == SQLITE_OK);
    assert(infoschemaCatalogFilter(first, 0, 0, 0, 0) == SQLITE_OK);
    assert(infoschemaNext(first) == SQLITE_OK);
    assert(infoschemaRowid(first, &id) == SQLITE_OK && id == 2);
    check_restart = 1;
    assert(infoschemaCatalogFilter(first, 0, 0, 0, 0) == SQLITE_OK);
    check_restart = 0;
    assert(restart_observed == 1 && !infoschemaEof(first));
    assert(infoschemaRowid(first, &id) == SQLITE_OK && id == 1);
    assert(infoschemaOpen(&tab.base, &second) == SQLITE_OK);
    assert(infoschemaCatalogFilter(second, 0, 0, 0, 0) == SQLITE_OK);
    assert(infoschemaClose(first) == SQLITE_OK);
    assert(infoschemaNext(second) == SQLITE_OK && !infoschemaEof(second));
    assert(infoschemaRowid(second, &id) == SQLITE_OK && id == 2);
    assert(infoschemaClose(second) == SQLITE_OK);
    assert(sqlite3_next_stmt(db, 0) == 0);
    assert(sqlite3_close(db) == SQLITE_OK);
    return 0;
}
