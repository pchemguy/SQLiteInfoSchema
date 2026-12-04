/* Exercise the exact SQLite C API open used by DB Browser's read-only probe. */
#include <assert.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "sqlite3.h"


int main(void) {
    sqlite3 *db = 0;
    sqlite3_stmt *stmt = 0;
    const char *path = "readonly-test.db";
    const char *omit = getenv("OMIT_INFOSCHEMA_AUTOACTIVATE");
    const char *compileOmit = getenv("INFOSCHEMA_TEST_COMPILE_OMIT");
    int manual = (omit && *omit) || (compileOmit && strcmp(compileOmit, "1") == 0);
    int rc;

    /* The companion must be in memory even when the host turns URI handling off. */
    assert(sqlite3_config(SQLITE_CONFIG_URI, 0) == SQLITE_OK);
    assert(sqlite3_open(path, &db) == SQLITE_OK);
    assert(sqlite3_exec(db, "CREATE TABLE IF NOT EXISTS example(value)", 0, 0, 0) == SQLITE_OK);
    assert(sqlite3_close(db) == SQLITE_OK);

    rc = sqlite3_open_v2(path, &db, SQLITE_OPEN_READONLY, 0);
    if (rc != SQLITE_OK) {
        fprintf(stderr, "Native read-only open failed (%d): %s\n", rc, sqlite3_errmsg(db));
        sqlite3_close(db);
        return 1;
    }
    assert(sqlite3_db_readonly(db, "main") == 1);
    assert(sqlite3_exec(db, "SELECT COUNT(*) FROM main.sqlite_master", 0, 0, 0) == SQLITE_OK);
    if (manual) {
        assert(sqlite3_db_readonly(db, "information_schema") == -1);
        assert(sqlite3_exec(db, "SELECT isa()", 0, 0, 0) == SQLITE_OK);
    }
    assert(sqlite3_db_readonly(db, "information_schema") == 0);
    assert(sqlite3_db_filename(db, "information_schema")[0] == '\0');
    assert(sqlite3_prepare_v2(db,
        "SELECT name FROM information_schema.main_schema", -1, &stmt, 0) == SQLITE_OK);
    assert(sqlite3_step(stmt) == SQLITE_ROW);
    assert(strcmp((const char *)sqlite3_column_text(stmt, 0), "example") == 0);
    assert(sqlite3_step(stmt) == SQLITE_DONE);
    assert(sqlite3_finalize(stmt) == SQLITE_OK);
    assert(sqlite3_exec(db, "CREATE TABLE main.forbidden(value)", 0, 0, 0) == SQLITE_READONLY);
    assert(sqlite3_close(db) == SQLITE_OK);
    return 0;
}
