# Environment inventory architecture

Extend the [existing descriptor table](../../ARCHITECTURE.md) with one optional entry. Its public view resolves through the same name templates as the other inventories. Its eponymous module reads the process environment directly, so it needs a native scan in place of a prepared SELECT. Reuse the existing declaration, innocuous configuration, planner and disconnect callbacks.

The module participates in the usual registration and rollback accounting. Each cursor captures a private copy on each scan. This lets the application complete a change between scans while an older cursor continues reading its own snapshot. The host must coordinate concurrent environment mutations during capture.

Use the Windows process environment block, the macOS runtime accessor or the POSIX environment vector. Normalize Windows text to UTF-8 and apply one formatting routine across platforms. Compile both the declaration and implementation blocks only when `SQLITE_ENABLE_ENVIRON` is defined and nonzero. Startup suppression is independent of this switch.

The module exposes the full environment through stored SQL even with schema trust disabled. The build switch is the deployment decision. Keep test and documentation examples confined to synthetic data.
