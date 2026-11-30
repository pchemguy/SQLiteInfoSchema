SQLite Info Schema v0.4.1 updates the Windows build and pytest setup for all eleven SQL shortcuts.

- The MSVC preset uses the dedicated `sqlite_ext_infoschema.bat` hook. It downloads or reuses the cached `infoschema.c` and adds it to the SQLite amalgamation. The Linux build hook and development utilities are in `tool/`.
- With the custom SQLite library installed in Python, run `python -m pytest` from the repository root or `infoschema/`. Both entry points find the Windows DLL helper. A build directory without the root README skips only the documentation example test.
- The Windows x64 MSVC and Linux GCC builds each passed all 50 tests from both directories. Runs without the root README passed 49 with one skip. [Windows verification](https://github.com/pchemguy/SQLiteInfoSchema/actions/runs/46470588526/job/142031040877)

Download `infoschema.c` and `infoschema.c.sha256` for the standalone extension source. The tagged source archive includes the build hooks, tests and documentation.
