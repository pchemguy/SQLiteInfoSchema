# Rename the runtime autoactivation switch

Revision 003 starts at main commit 59e960067b54ae9e6a125eed9275954b45aed79e and returns to main.

- A-001. Rename the environment variable to SQLITE_OMIT_INFOSCHEMA_AUTOACTIVATE on Windows and POSIX. Retire the old spelling. Preserve the existing compile-time flag, nonempty-value semantics and manual activation. Update current documentation and tests. Verify both build modes and the desktop client workflows.
