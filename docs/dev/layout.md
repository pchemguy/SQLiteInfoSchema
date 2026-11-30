# SQLite Info Schema repository layout

All paths are relative to the repository root. The extension is built into SQLite. Its public interface is the eleven SQL table names and their columns. The C entry point serves the generated SQLite dispatcher. The [specification](SPEC.md) and its [reference queries](spec/shortcuts.md) define the SQL interface.

## Extension source

| Owner | Contents |
| --- | --- |
| [src/infoschema.c](../../src/infoschema.c) | The existing source template owns both entry points. The built-in `sqlite3InfoschemaInit(db)` delegates to the private `infoschemaInit(db)`. Every SQL object registration call belongs inside `infoschemaInit`. |
| Private definitions in the same file | The immutable `InfoschemaDef` entries hold names, column declarations, and backing SQL. The four catalog predicates are defined here and shared with the corresponding `stats` counts. The SQL ships with the compiled module. |
| Private virtual table code in the same file | One `sqlite3_module` supplies the callbacks for every name. The connected table (`InfoschemaVtab`) and per-scan cursor (`InfoschemaCursor`) own the state identified in the [component decomposition](DECOMPOSITION.md). |

This single C source is the input to the amalgamation. Applications use SQLite's existing interface. The dispatcher generator supplies the internal entry point declaration, so the extension needs no public C header or separately distributed binary.

## Build inputs and outputs

| Repository path | Responsibility |
| --- | --- |
| [sqlite_msbuild_extra.bat](../../sqlite_msbuild_extra.bat) and [sqlite_msbuild.bat](../../sqlite_msbuild.bat) | The preset currently selects the Alphabet example and is the place to enable Info Schema for the project build. The driver discovers root `sqlite_ext_*` hooks, runs the SQLite MSVC build, and collects the resulting binaries. |
| `sqlite_ext_infoschema.bat` (proposed) | When selected, this root hook stages the repository's own `src/infoschema.c`, adds the `SQLITE_ENABLE_INFOSCHEMA` compiler define, invokes the existing Tcl helpers in the staging directory, and adds the staged source to `EXTRA_SRC`. The driver owns inclusion of the generated dispatcher. |
| [tool/patch_sqlite_misc_autoext.tcl](../../tool/patch_sqlite_misc_autoext.tcl) and [tool/bundle_extra_src.tcl](../../tool/bundle_extra_src.tcl) | Existing harness helpers generate the guarded dispatcher call and prepare the staged C source for amalgamation. They operate on build copies. |
| `out/` (generated) | The staged `infoschema.c` and generated `misc_ext_init.c` belong in `out/build/tsrc/`. SQLite builds in `out/build/`. The driver collects the Windows shell and library as `out/bin/sqlite3.exe` and `out/bin/sqlite3.dll`, SQLite headers in `out/include/`, and link libraries under `out/lib/`. Edit the tracked source, hook, or generator when a generated file needs to change. |

New development utilities go under `tools/` when needed. Document each utility's purpose, invocation, inputs, outputs, dependencies, and side effects there. This includes any reusable driver for verification on a host without MSVC. That check uses a disposable build directory and the same tracked C source, feature define, and generated dispatcher as the target build. The Info Schema hook belongs at the root because the MSVC driver discovers it by filename.

## Tests and documentation

| Repository path | Responsibility |
| --- | --- |
| [infoschema/pytest.ini](../../infoschema/pytest.ini) and `infoschema/tests/` (planned test directory) | The existing configuration discovers `test_*.py` under `tests` relative to `infoschema/`. Keep SQL tests and shared connection and registration fixtures here. File-backed databases and test binaries belong in pytest temporary directories. Verify the custom SQLite build in the shell and in the library used by the tests. Compare each shortcut with its reference SQL on the same handle. |
| `infoschema/tests/native/` (test support when needed) | Small C fixtures for controlled registration, allocation, prepare, or step failures and statement-lifetime observations belong with their pytest callers. Build any instrumented code for tests only and keep its symbols out of the production SQL and C interfaces. |
| [pyenv/](../../pyenv) | The Conda bootstrap and environment definition provide the Python test environment. |
| [README.md](../../README.md) and [AGENTS.md](../../AGENTS.md) | The README owns the user-facing build, verification, and query examples as capabilities land. Contributor guidance links to the governing documents and verified entry points. |
| [docs/dev/](.) | The [brief](PROJECT.md), [architecture](ARCHITECTURE.md), [decomposition](DECOMPOSITION.md), [specification](SPEC.md), and [plan](PLAN.md) own scope, integration, C interfaces and lifetimes, SQL behavior, and delivery order respectively. The [reference SQL](spec/shortcuts.md) is the independent contract for comparisons with the compiled definitions. |
