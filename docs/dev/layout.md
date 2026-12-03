# SQLite Info Schema repository layout

All paths are relative to the repository root. The extension is built into SQLite. Its public interface consists of the `is__` virtual tables, the `pragma_schema` module, and the companion views created by `isa()`. The C entry point serves the generated SQLite dispatcher. The [specification](SPEC.md) and its [reference queries](spec/shortcuts.md) define the SQL interface.

## Extension source

| Owner | Contents |
| --- | --- |
| [src/infoschema.c](../../src/infoschema.c) | The existing source template owns both entry points. The built-in `sqlite3InfoschemaInit(db)` delegates to the private `infoschemaInit(db)`. Every SQL object registration call belongs inside `infoschemaInit`. |
| Private definitions in the same file | The immutable `InfoschemaDef` entries hold names, column declarations, and backing SQL. The first entry defines the mixed main catalog and its visible native rowid. The type-specific catalog queries own their predicates. The statistics backing query reads the catalog and inventory virtual tables for its counts. The SQL ships with the compiled module. |
| Private activation code in the same file | `infoschemaInitActivate` and its SQL callback own prefix normalization, saved values and creation of the backing table and its companion views on the calling handle. [Activation tests](../../infoschema/tests/test_activation.py) exercise manual and startup paths. |
| Private virtual table code in the same file | The shortcut module and the named catalog module share the scan callbacks. The connected table (`InfoschemaVtab`) and per-scan cursor (`InfoschemaCursor`) own the state identified in the [component decomposition](DECOMPOSITION.md). |

This single C source is the input to the amalgamation. Applications use SQLite's existing interface. The dispatcher generator supplies the internal entry point declaration, so the extension needs no public C header or separately distributed binary.

## Build inputs and outputs

| Repository path | Responsibility |
| --- | --- |
| [sqlite_msbuild_extra.bat](../../sqlite_msbuild_extra.bat) and [sqlite_msbuild.bat](../../sqlite_msbuild.bat) | The preset enables Info Schema. The driver discovers root `sqlite_ext_*` hooks, runs the SQLite MSVC build, and collects the resulting binaries. |
| [sqlite_ext_infoschema.bat](../../sqlite_ext_infoschema.bat) | The hook downloads or reuses `out/cache/SQLiteInfoSchema/src/infoschema.c`, stages it, adds the `SQLITE_ENABLE_INFOSCHEMA` compiler define, invokes the Tcl helpers in the staging directory, and adds the staged source to `EXTRA_SRC`. The driver includes the generated dispatcher. |
| [tool/patch_sqlite_misc_autoext.tcl](../../tool/patch_sqlite_misc_autoext.tcl) and [tool/bundle_extra_src.tcl](../../tool/bundle_extra_src.tcl) | Existing harness helpers generate the guarded dispatcher call and prepare the staged C source for amalgamation. They operate on build copies. |
| `out/` (generated) | The staged `infoschema.c` and generated `misc_ext_init.c` belong in `out/build/tsrc/`. SQLite builds in `out/build/`. The driver collects the Windows shell and library as `out/bin/sqlite3.exe` and `out/bin/sqlite3.dll`, SQLite headers in `out/include/`, and link libraries under `out/lib/`. Edit the tracked source, hook, or generator when a generated file needs to change. |

New development utilities go under `tool/` when needed. Document each utility's purpose, invocation, inputs, outputs, dependencies, and side effects there. This includes any reusable driver for verification on a host without MSVC. That check uses a disposable build directory and the same tracked C source, feature define, and generated dispatcher as the target build. The Info Schema hook belongs at the root because the MSVC driver discovers it by filename.

The shared virtual-table constructor in `src/infoschema.c` owns the innocuous configuration. The stored-view and trigger comparisons in `infoschema/tests/test_surface.py`, authorization checks in `test_catalog.py` and constructor fault path in `native/faults.c` cover the feature. The phase evidence is in [the campaign archive](features/001_335f2a9-innocuous-vtables/README.md).

## Tests and documentation

| Repository path | Responsibility |
| --- | --- |
| [pytest.ini](../../pytest.ini), [infoschema/pytest.ini](../../infoschema/pytest.ini) and `infoschema/tests/` | Both configurations discover the same `test_*.py` files and locate the DLL helper in `tool/`. Keep SQL tests and shared connection and registration fixtures here. File-backed databases and test binaries belong in pytest temporary directories. Verify the custom SQLite build in the shell and in the library used by the tests. Compare each shortcut with its reference SQL on the same handle. |
| `infoschema/tests/native/` (test support when needed) | Small C fixtures for controlled registration, allocation, prepare, or step failures and statement-lifetime observations belong with their pytest callers. The fault fixture checks the attempted module names in registration order. Build any instrumented code for tests only and keep its symbols out of the production SQL and C interfaces. |
| [pyenv/](../../pyenv) | The Conda bootstrap and environment definition provide the Python test environment. |
| [README.md](../../README.md) and [AGENTS.md](../../AGENTS.md) | The README owns the user-facing build, verification, and query examples as capabilities land. Contributor guidance links to the governing documents and verified entry points. |
| [docs/dev/](.) | The [brief](PROJECT.md), [architecture](ARCHITECTURE.md), [decomposition](DECOMPOSITION.md), [specification](SPEC.md), and [plan](PLAN.md) own scope, integration, C interfaces and lifetimes, SQL behavior, and delivery order respectively. The [reference SQL](spec/shortcuts.md) is the independent contract for comparisons with the compiled definitions. |
