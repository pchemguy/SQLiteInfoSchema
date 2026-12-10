# Phase 3 — Process environment

[Implementation](3.1.md) · [Cumulative and desktop checks](3.2.md) · [Contract](FEATURE-SPEC.md) · [Tasks](FEATURE-TASKS.md)

Linux x86-64 pytest runs used the loadable library with SQLite 3.46.1 and the bundled initializer with SQLite 3.50.4. Each run specified the expected build state independently of the detected module.

| SQLITE_ENABLE_ENVIRON | Loadable | Bundled | Views |
| --- | --- | --- | --- |
| Undefined | 114 passed, 2 skipped | 114 passed, 2 skipped | 18 |
| 0 | 114 passed, 2 skipped | 114 passed, 2 skipped | 18 |
| 1 | 116 passed | 116 passed | 19 |
| 2 | 116 passed | 116 passed | 19 |

The only skips were the two enabled-only trust cases. The disabled checks still verified absence of both interfaces. The C11 loadable and standalone core builds compiled with `-Wall -Wextra -Werror`. The README example returned the documented JSON and two rows from `json_each` in both enabled runtimes. [Platform checks and limitations](3.1.md) distinguish cross-compilation from native execution.
