# Test relocation results

A-001 completed. Moved the two test modules, conftest.py and schema.sql from tests/ into infoschema/tests/. Adjusted the inventory reference path for the extra directory level. The nested pytest configuration discovers tests/ relative to infoschema/ and no longer adds an unrelated src directory to Python's search path. The README and layout point to the new location.

On Linux with SQLite 3.53.1, the baseline suite passed all 21 cases. After relocation, all 21 passed from the repository root with `python -m pytest -q infoschema/tests` and from infoschema/ with `python -m pytest -q`. Both runs used the locally compiled extension. A byte comparison confirmed that the schema fixture still matches the supplied reference schema.
