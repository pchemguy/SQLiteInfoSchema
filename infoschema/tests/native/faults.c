/* Inject one failure at an API boundary in a private copy of the implementation. */
#include <assert.h>
#include <string.h>
#include "sqlite3.h"

static int refuse_call, registrations, deny_alloc, deny_prepare, deny_step;

static int deny_config, configurations;


static int configure_table(sqlite3 *db, int option) {
    assert(option == SQLITE_VTAB_INNOCUOUS);
    ++configurations;
    return deny_config ? SQLITE_AUTH : sqlite3_vtab_config(db, option);
}


static int register_module(sqlite3 *db, const char *name, const sqlite3_module *mod,
                           void *data) {
    assert(registrations == 0 && strcmp(name, "infoschema_helper") == 0);
    if (++registrations == refuse_call) return SQLITE_BUSY;
    return sqlite3_create_module(db, name, mod, data);
}


static void *allocate(sqlite3_uint64 n) {
    return deny_alloc ? 0 : sqlite3_malloc64(n);
}


static int prepare(sqlite3 *db, const char *sql, int n, sqlite3_stmt **stmt,
                   const char **tail) {
    if (deny_prepare) {
        *stmt = 0;
        return SQLITE_AUTH;
    }
    return sqlite3_prepare_v2(db, sql, n, stmt, tail);
}


static int step(sqlite3_stmt *stmt) {
    return deny_step ? SQLITE_IOERR : sqlite3_step(stmt);
}


#define SQLITE_CORE 1
#define SQLITE_ENABLE_INFOSCHEMA 1
#define sqlite3InfoschemaInit testInfoschemaInit
#define sqlite3ExtraAutoExtInit testDispatcher
#define sqlite3_create_module register_module
#define sqlite3_malloc64 allocate
#define sqlite3_vtab_config configure_table
#define sqlite3_prepare_v2 prepare
#define sqlite3_step step
#include "infoschema.c"
#include "misc_ext_init.c"
#undef sqlite3_create_module
#undef sqlite3_malloc64
#undef sqlite3_vtab_config
#undef sqlite3_prepare_v2
#undef sqlite3_step


static int observe_connect(sqlite3 *db, void *aux, int argc, const char *const *argv,
                           sqlite3_vtab **out, char **error) {
    int rc = infoschemaCatalogConnect(db, aux, argc, argv, out, error);
    if (deny_config) {
        assert(rc == SQLITE_AUTH);
        assert(*out == 0);
    }
    return rc;
}


static void caller_error(sqlite3 *db, int expected) {
    sqlite3_stmt *outer = 0;
    assert(sqlite3_prepare_v2(db, "SELECT * FROM probe_funcs", -1, &outer, 0) == SQLITE_OK);
    assert(sqlite3_step(outer) == expected);
    assert(sqlite3_finalize(outer) == expected);
    assert(sqlite3_next_stmt(db, 0) == 0);
}


int main(void) {
    sqlite3 *db = 0;
    sqlite3_vtab *out = 0;
    sqlite3_vtab_cursor *cur = 0;
    sqlite3_stmt *healthy = 0;
    sqlite3_module probe = infoschemaCatalogModule;
    assert(sqlite3_open(":memory:", &db) == SQLITE_OK);
    refuse_call = 1;
    assert(testDispatcher(db) == SQLITE_BUSY && registrations == 1);
    registrations = 0;
    refuse_call = 0;
    assert(testDispatcher(db) == SQLITE_OK);
    assert(registrations == 1);
    deny_alloc = 1;
    assert(infoschemaConnect(db, (void *)&infoschemaCatalogDef, 0, 0, &out, 0) == SQLITE_NOMEM);
    assert(out == 0);
    assert(infoschemaOpen(0, &cur) == SQLITE_NOMEM && cur == 0);
    deny_alloc = 0;
    probe.xCreate = probe.xConnect = observe_connect;
    assert(sqlite3_create_module(db, "application_probe", &probe, (void *)&infoschemaCatalogDef) == SQLITE_OK);
    configurations = 0;
    deny_config = 1;
    assert(sqlite3_exec(db, "CREATE VIRTUAL TABLE temp.probe_funcs "
                        "USING application_probe(NULL, 'function_list')", 0, 0, 0) == SQLITE_AUTH);
    assert(configurations == 1);
    deny_config = 0;
    assert(sqlite3_exec(db, "CREATE VIRTUAL TABLE temp.probe_funcs "
                        "USING application_probe(NULL, 'function_list')", 0, 0, 0) == SQLITE_OK);
    deny_prepare = 1;
    caller_error(db, SQLITE_AUTH);
    deny_prepare = 0;
    deny_step = 1;
    caller_error(db, SQLITE_IOERR);
    deny_step = 0;
    assert(sqlite3_prepare_v2(db, "SELECT name FROM probe_funcs", -1, &healthy, 0) == SQLITE_OK);
    assert(sqlite3_step(healthy) == SQLITE_ROW);
    deny_step = 1;
    assert(sqlite3_step(healthy) == SQLITE_IOERR);
    assert(sqlite3_finalize(healthy) == SQLITE_IOERR);
    deny_step = 0;
    assert(sqlite3_exec(db, "SELECT * FROM probe_funcs", 0, 0, 0) == SQLITE_OK);
    assert(sqlite3_next_stmt(db, 0) == 0);
    assert(configurations == 2);
    assert(sqlite3_exec(db, "SELECT isa()", 0, 0, 0) == SQLITE_OK);
    assert(sqlite3_prepare_v2(db, "SELECT value FROM information_schema.stats WHERE name='modules'",
                             -1, &healthy, 0) == SQLITE_OK);
    assert(sqlite3_step(healthy) == SQLITE_ROW);
    {
        sqlite3_stmt *modules = 0;
        int rc;
        int count = 0, saw_application_module = 0;
        assert(sqlite3_prepare_v2(db, "PRAGMA module_list", -1, &modules, 0) == SQLITE_OK);
        while ((rc = sqlite3_step(modules)) == SQLITE_ROW) {
            const char *name = (const char *)sqlite3_column_text(modules, 0);
            if (strncmp(name, "pragma_", sizeof("pragma_") - 1) != 0) ++count;
            saw_application_module |= strcmp(name, "application_probe") == 0;
        }
        assert(rc == SQLITE_DONE && saw_application_module);
        assert(sqlite3_column_int(healthy, 0) == count);
        assert(sqlite3_finalize(modules) == SQLITE_OK);
    }
    assert(sqlite3_finalize(healthy) == SQLITE_OK);
    assert(sqlite3_close(db) == SQLITE_OK);
    return 0;
}
