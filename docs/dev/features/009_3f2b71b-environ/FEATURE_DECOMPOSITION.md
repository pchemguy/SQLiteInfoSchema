# Environment cursor and interfaces

| Component | Contract |
| --- | --- |
| Descriptor | Provide the fixed module name, the two TEXT columns and the complete view template. Select native callbacks for this entry. Keep the existing SQL scan for ordinary entries. |
| Platform reader | Copy the process environment at xFilter. Read Windows UTF-16 with GetEnvironmentStringsW and release the original block with FreeEnvironmentStringsW. Use *_NSGetEnviron() on macOS and environ on other supported POSIX hosts. Copy borrowed entries before returning. |
| Cursor | xOpen starts empty. xFilter releases the previous snapshot and positions the new one at the first valid entry. xNext advances once, xEof detects exhaustion, xRowid counts from one and xClose releases cursor storage. |
| Projection | Locate the name delimiter independently of any equals signs in the value. Keep a leading equals sign in Windows drive entries. Return the name or format only the requested value. |
| Formatting | Split on PATH_LIST_SEP and apply the [brief](FEATURE.md) to each field. Use SQLite allocation and propagate size and memory failures to the caller. Keep all variable contents out of SQL statement text and error messages. |

The scan uses the existing virtual table contract for SQL filtering, read-only access and trust. No new scalar functions or persistent tables are needed.
