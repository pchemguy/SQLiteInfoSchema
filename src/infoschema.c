/*
** infoschema.c
**
** SQLite extension providing:
**
*/

/************** Begin  candidate infoschema.h ******************************************/
#ifndef INFOSCHEMA_H
#define INFOSCHEMA_H

#ifndef SQLITE_CORE
# include "sqlite3ext.h"
  SQLITE_EXTENSION_INIT1
#else
# include "sqlite3.h"
#endif


#endif /* INFOSCHEMA_H */
/************** End of candidate infoschema.h ******************************************/
/* #include "infoschema.h" */


/*
** Register the extension's SQL function and virtual tables.
*/
static int infoschemaInit(sqlite3 *db) {
    static const int flags = SQLITE_UTF8 | SQLITE_DETERMINISTIC | SQLITE_INNOCUOUS;
    int rc = SQLITE_OK;

    return rc;
}


#ifdef SQLITE_CORE


int sqlite3InfoschemaInit(sqlite3 *db) {
    return infoschemaInit(db);
}


#else


# if defined(_WIN32)
__declspec(dllexport)
# endif
int sqlite3_infoschema_init(
    sqlite3 *db,
    char **pzErrMsg,
    const sqlite3_api_routines *pApi
) {
    SQLITE_EXTENSION_INIT2(pApi);
    (void)pzErrMsg;  /* Unused parameter */
    return infoschemaInit(db);
}


#endif /* SQLITE_CORE */
