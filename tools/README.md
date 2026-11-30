# Linux build hook

Copy [sqlite_ext_infoschema.sh](sqlite_ext_infoschema.sh) into a writable checkout of the upstream GCC harness. The driver sources the hook, stages this checkout's C file, and generates a dispatcher guarded by `SQLITE_ENABLE_INFOSCHEMA`. The driver supplies `add_source` and runs the Tcl helpers on build copies.

From the Info Schema repository root, set `GCC_HARNESS` to the absolute path of the upstream `Current/GCC` directory and run these Bash commands. This selection builds SQLite with Info Schema as its only project hook contributing a source.

```bash
export INFOSCHEMA_ROOT="$PWD"
cp tools/sqlite_ext_infoschema.sh "$GCC_HARNESS/"
USE_EXTRAS=1 SQLITE_ENABLE_PBLOB=0 "$GCC_HARNESS/sqlite_build.sh" --preset bare
```

The harness requires its documented GCC, Make and system tools. It downloads and caches SQLite, builds in its own `out/` directory, and produces `out/bin/sqlite3`, headers and libraries. Set `OUT_DIR` for a different output directory. Rebuild after editing the C source. [Upstream GCC build and Conda instructions](https://github.com/pchemguy/SQLite-ICU-MinGW/tree/master/Current/GCC)
