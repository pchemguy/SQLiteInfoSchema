# Python-relative SQLite path verification

Revision `014_110e99d` completes [A-001](REVISION-PLAN.md) from [110e99d5653ed5b4a215251865d51b83b980ca62](https://github.com/pchemguy/SQLiteInfoSchema/commit/110e99d5653ed5b4a215251865d51b83b980ca62) on `revision/014_110e99d-python-sqlite-path`. The [plan commit](https://github.com/pchemguy/SQLiteInfoSchema/commit/653456e09263257ceb7121b009efae508e0cfff1) precedes the test changes. The integration target is `main`.

The [identity test](../../../../infoschema/tests/test_sqlite_path.py) now uses the interpreter's installation layout. It no longer consumes a manual path setting or resolves a SQLite function address. File identity tolerates aliases while the lifetime tests retain the original comparison of scalar, helper and view values. The [README](../../../../README.md#how-pytest-identifies-sqlite) describes the locations and limits. No C or build changes were required.

## Non-Conda and bundled Python

- Before the change, standalone Python 3.12.16 with SQLite 3.53.1 embedded raised AttributeError because its built-in module has no file attribute. All 130 tests passed after the change, both with a bare invocation and with the full interpreter path.
- On Linux, the loadable extension ran under system Python 3.13.5 with SQLite 3.46.1 in a multiarch directory. For bundled runs, isolated Python 3.13.5 prefixes contained the tested SQLite 3.50.4 library under lib. Each build ran in automatic and manual-only modes with environment access enabled and disabled. Each enabled configuration passed 130 tests. Each disabled configuration passed 127 and skipped the three feature-specific cases.
- A symlink to the expected file passed. Forcing an interpreter to load a different prefix's library produced the expected assertion failure.

## Windows package inspection

The resolver located the DLL in files extracted from the [CPython 3.13.5 standard installer](https://www.python.org/ftp/python/3.13.5/amd64/lib.msi), the [embeddable package](https://www.python.org/ftp/python/3.13.5/python-3.13.5-embed-amd64.zip) and [Anaconda's Windows SQLite package](https://repo.anaconda.com/pkgs/main/win-64/sqlite-3.45.3-h2bbff1b_0.conda). These checks exercised file layout on Linux. Windows and macOS runtimes were unavailable. Nine parameterized layout cases also check base installation selection for virtual environments.
