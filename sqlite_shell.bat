@echo off

set "SQLITE_OMIT_INFOSCHEMA_AUTOACTIVATE="
set "SQLITE_INFOSCHEMA_NAME=INformation_schema"
set "SQLITE_INFOSCHEMA_SUFFIX=__QQ"

set QUERY=^
    SELECT * FROM pragma_database_list; ^
    SELECT ''; ^
    SELECT * FROM %SQLITE_INFOSCHEMA_NAME%.sqlite_schema;

echo:
"%~dp0out\bin\sqlite3.exe" -batch ":memory:" ".mode column --wrap 0" "%QUERY%"
