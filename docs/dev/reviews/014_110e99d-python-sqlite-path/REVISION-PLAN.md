# Derive the expected SQLite library from Python

Revision `014_110e99d` starts from [main, 110e99d5653ed5b4a215251865d51b83b980ca62](https://github.com/pchemguy/SQLiteInfoSchema/commit/110e99d5653ed5b4a215251865d51b83b980ca62) on `revision/014_110e99d-python-sqlite-path` and returns to `main`. The maintainer requested an independent expectation based on the Python executable, including bundled Conda and standalone Python layouts. Keep the C implementation, activation settings and public SQL unchanged.

## A-001 — Check the library installed with Python

Replace the manual path override and loader inspection in the [identity test](../../../../infoschema/tests/test_sqlite_path.py) with paths relative to the active interpreter. Account for the different locations used by Anaconda, regular and embedded Windows Python, and Unix Python. Compare file identity so symlink aliases work. Keep the checks for disabled features, registration, the position of the measurement and equality between the SQL interfaces.

Update the [pytest guide](../../../../README.md#run-the-tests). Check representative layouts, distinct files, startup modes, loadable and bundled builds, and non-Conda Python. Record executed tests and platform limits in REVISION-REPORT.md before integration.
