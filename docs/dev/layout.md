# SQLite Info Schema repository layout

The extension source is compiled into SQLite. The repository holds its source, build integration, executable verification and design documentation.

## Extension source

| Path | Responsibility |
| --- | --- |
| [src/infoschema.c](../../src/infoschema.c) | Dispatcher entry, SQL registration, module definitions and cursors, and the companion activation lifecycle. A guarded candidate header contains the SQLite dependency, type definitions, SQL data, and the module descriptor with its private callback declarations. Routine bodies are in the implementation section of the same source file. The [decomposition](DECOMPOSITION.md) assigns responsibility within the file. |

## Build inputs and outputs

| Path | Responsibility |
| --- | --- |
| [sqlite_msbuild_extra.bat](../../sqlite_msbuild_extra.bat), [sqlite_msbuild.bat](../../sqlite_msbuild.bat) | Windows build preset and driver. The driver discovers root `sqlite_ext_*` hooks and collects the custom build. |
| [sqlite_ext_infoschema.bat](../../sqlite_ext_infoschema.bat) | MSVC Info Schema hook. Uses the cached source under `out/cache/SQLiteInfoSchema/src/` or fetches it from the repository's `main` branch. Stages the source, adds the feature define, runs the Tcl helpers and adds the source to `EXTRA_SRC`. |
| [tool/sqlite_ext_infoschema.sh](../../tool/sqlite_ext_infoschema.sh) | Upstream GCC harness hook. Sources the checked-out `src/infoschema.c` from `INFOSCHEMA_ROOT` through the harness's `add_source`. |
| [tool/patch_sqlite_misc_autoext.tcl](../../tool/patch_sqlite_misc_autoext.tcl), [tool/bundle_extra_src.tcl](../../tool/bundle_extra_src.tcl) | Dispatcher generation and amalgamation staging helpers. |
| Selected build output directory | Holds staged `build/tsrc/infoschema.c` and generated dispatcher, SQLite headers, shell and shared library. MSVC places the shell and DLL in `out/bin/` and the import library under `out/lib/`. The GCC layout and Conda mapping procedure are in the [build guide](../../tool/README.md). |

## Tests and documentation

| Path | Responsibility |
| --- | --- |
| [pytest.ini](../../pytest.ini), [infoschema/pytest.ini](../../infoschema/pytest.ini) | Both entry points collect the same suite. Runtime fixtures use the selected build and verify the loaded library. |
| [test_catalog.py](../../infoschema/tests/test_catalog.py), [catalog.sql](../../infoschema/tests/catalog.sql) | Catalog fixtures, rowids, schema selection, named instances, transactions, and authorization. |
| [test_inventories.py](../../infoschema/tests/test_inventories.py), [test_funcs.py](../../infoschema/tests/test_funcs.py), [test_stats.py](../../infoschema/tests/test_stats.py) | Native inventories, live registration data, value and comparison semantics, and schema-aware statistics. |
| [test_activation.py](../../infoschema/tests/test_activation.py) | Companion source mappings, defaults, alias and prefix, ownership, startup modes, read-only main, caller transactions, and failure recovery. |
| [test_cursor.py](../../infoschema/tests/test_cursor.py), [native probes](../../infoschema/tests/native) | Independent cursor scans and native constructor, restart, failure, and read-only checks. |
| [test_surface.py](../../infoschema/tests/test_surface.py), [test_runtime.py](../../infoschema/tests/test_runtime.py), [contracts.py](../../infoschema/tests/contracts.py) | Integrated shell and Python verification, persisted SQL, README examples, and shared reference comparisons. |
| [README.md](../../README.md), [tool/README.md](../../tool/README.md) | User setup, SQL examples, migration guidance, and build and test commands. |
| [SPEC.md](SPEC.md), [reference SQL](spec/shortcuts.md) | Current contract and independent view queries. The test harness reads the SQL fences by view heading. |
| [PLAN.md](PLAN.md), [TASKS.md](TASKS.md) | Construction order and matching work units for the current design. |
