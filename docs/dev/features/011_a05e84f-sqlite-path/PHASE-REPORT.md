# Phase 4 — SQLite binary path

[T-008](4.1.md) and [T-009](4.2.md) satisfy the [accepted contract](FEATURE-SPEC.md). The guarded scalar and one extra stats row share a connection-specific engine address. Existing view names, activation behavior and the standalone reference SQL remain unchanged.

## Linux verification

| SQLITE_ENABLE_ENVIRON | Loadable on SQLite 3.46.1 | Bundled with SQLite 3.50.4 |
| --- | --- | --- |
| Omitted | 117 passed, 3 skipped | 117 passed, 3 skipped |
| 0 | 117 passed, 3 skipped | 117 passed, 3 skipped |
| 1 | 120 passed | 120 passed |
| 2 | 120 passed | 120 passed |

The disabled builds skip two environment cases and the positive engine identity check. Negative checks still require the scalar and measurement to be absent. GCC compiled the loadable, standalone core object and manual-only extension with `-std=c11 -Wall -Wextra -Werror`. A separate bundled build using the generated dispatcher passed all 120 tests with an explicit expected library path. [Image identity, failure injection and manual-only checks](4.1.md) · [Desktop results](4.2.md)

The README queries and view columns were checked on enabled and disabled builds of both kinds. The standalone reference comparison verifies the optional row before comparing all remaining rows. A nonzero switch also makes the function visible in live registration counts.

## Platform limits

Zig cross-compiled objects for x86-64 Windows and arm64 macOS with the feature enabled, disabled and enabled in a manual-only core. Windows, macOS and BSD runtime behavior and native MSVC compilation remain unverified.
