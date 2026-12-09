@echo off

set "USE_ICU=0"
set "USE_ZLIB=0"
set "SQLITE_EXTRA=0"
set "USE_EXTRAS=1"
set "USE_TEST=0"

set "SQLITE_ENABLE_INFOSCHEMA=1"
set "SQLITE_INFOSCHEMA_NAME=information_schema"
set "SQLITE_INFOSCHEMA_SUFFIX="

call "%~dp0sqlite_msbuild.bat"
