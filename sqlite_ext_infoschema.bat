@echo off
if not "%SQLITE_ENABLE_INFOSCHEMA%"=="1" exit /b 0

copy /y "%~dp0src\infoschema.c" "%TSRC%\infoschema.c" >nul || exit /b 1
pushd "%TSRC%" || exit /b 1
call :PREPARE
if errorlevel 1 (
    popd
    exit /b 1
)
popd
set "OPT_XTRA=%OPT_XTRA% -DSQLITE_ENABLE_INFOSCHEMA"
set EXTRA_SRC=%EXTRA_SRC% ""%TSRC%\infoschema.c""
exit /b 0

:PREPARE
"%TCLSH_CMD%" "%TOOLDIR%\patch_sqlite_misc_autoext.tcl" infoschema.c || exit /b 1
"%TCLSH_CMD%" "%TOOLDIR%\bundle_extra_src.tcl" infoschema.c || exit /b 1
exit /b 0
