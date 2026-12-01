# Linux build hook

Copy [sqlite_ext_infoschema.sh](sqlite_ext_infoschema.sh) into a writable checkout of the upstream GCC harness. The driver sources the hook, stages this checkout's C file, and generates a dispatcher guarded by `SQLITE_ENABLE_INFOSCHEMA`. The driver supplies `add_source` and runs the Tcl helpers on build copies.

From the Info Schema repository root, set `GCC_HARNESS` to the absolute path of the upstream `Current/GCC` directory and run these Bash commands. The bare preset omits ICU and stock extensions. Disable ICUex, RegexpMatches and PBlob so only the local Info Schema hook contributes a source.

```bash
export INFOSCHEMA_ROOT="$PWD"
cp tool/sqlite_ext_infoschema.sh "$GCC_HARNESS/"
USE_EXTRAS=1 SQLITE_ENABLE_ICUEX=0 SQLITE_ENABLE_REGEXPMATCHES=0 SQLITE_ENABLE_PBLOB=0 \
  "$GCC_HARNESS/sqlite_build.sh" --preset bare
```

The harness requires its documented GCC, Make and system tools. It downloads and caches SQLite, builds in its own `out/` directory, and produces `out/bin/sqlite3`, headers and libraries. Set `OUT_DIR` for a different output directory. Rebuild after editing the C source. [Upstream GCC build and Conda instructions](https://github.com/pchemguy/SQLite-ICU-MinGW/tree/master/Current/GCC)

## Run pytest with the custom library

From the Info Schema repository root, prepare the same local hook as above. The upstream wrapper bootstraps Conda in its output directory, builds SQLite and installs the shared library in the prefix. It verifies the file actually mapped by Python against the build.

```bash
export INFOSCHEMA_ROOT="$PWD"
cp tool/sqlite_ext_infoschema.sh "$GCC_HARNESS/"
USE_EXTRAS=1 SQLITE_ENABLE_ICUEX=0 SQLITE_ENABLE_REGEXPMATCHES=0 SQLITE_ENABLE_PBLOB=0 \
  "$GCC_HARNESS/sqlite_build_conda.sh" --preset bare
"$GCC_HARNESS/out/conda/bin/python" -m pytest
```

For a different output directory, use its `conda/bin/python`. On Windows, install the project's built `out\bin\sqlite3.dll` in the matching Python environment and run `python -m pytest` from the repository root. The fixture compares the Linux mapping or loaded Windows DLL byte for byte against the build. Set `INFOSCHEMA_BUILD` to the full output directory when using a separate build. To print the interpreter, library path and SQLite source ID, select `-s -k fresh_python_connection`.

With that Python environment active, you can also run `pytest` from `infoschema/`. The Windows fixture uses `tool/sqlite3_dll_path.py` from the project. A build workspace that omits the root `README.md` skips only the README example test.

The native pytest cases compile small C programs in pytest's temporary directory. Keep the build headers, import or shared library, and generated `build/tsrc/misc_ext_init.c` under the selected output root. Run Windows tests from a Developer Command Prompt with `cl` available. Linux uses `CC` or `cc`.

To test alongside the other upstream project extensions, use the same local hook with `"$GCC_HARNESS/sqlite_build_conda.sh" --preset full` and run the same pytest command. The full preset also needs the ICU and zlib development files described in the upstream GCC instructions.

When ICU comes from the harness's Conda prefix, the following invocation supplies its pkg-config directory and records its library directory in the binary's runtime search path. Run it after bootstrapping that prefix.

```bash
prefix="$GCC_HARNESS/out/conda"
PKG_CONFIG_PATH="$prefix/lib/pkgconfig${PKG_CONFIG_PATH:+:$PKG_CONFIG_PATH}" \
LDFLAGS="-Wl,-rpath,$prefix/lib${LDFLAGS:+ $LDFLAGS}" \
    "$GCC_HARNESS/sqlite_build_conda.sh" --preset full
```
