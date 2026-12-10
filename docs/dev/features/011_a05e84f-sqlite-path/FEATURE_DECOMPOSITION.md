# Binary path components

| Owner | Responsibility |
| --- | --- |
| Initializer | Register the zero-argument function with UTF-8 and SQLITE_INNOCUOUS. Associate its image address with the connection via application data. Keep registration independent of isa() and unwind new callbacks on failure. |
| Address | In a loadable build, capture the incoming SQLite API table address during initialization. The bundled build uses a private static anchor. Neither address needs a destructor. |
| Windows | Use GetModuleHandleExW with FROM_ADDRESS and UNCHANGED_REFCOUNT. Read the module filename without truncation. Convert to UTF-8 and release transient storage. Do not free a borrowed module handle. |
| Linux, macOS and BSD | Use dladdr on supported targets and copy a nonempty dli_fname into a SQLite result. Expose declarations before system headers where required. Account for libdl at link time. Unsupported targets return NULL. |
| Stats | Insert a single conditional UNION ALL term after sqlite_version. The existing projection forwards the result unchanged. |

Use the embedded header and implementation blocks after the existing environment declarations and routines. The optional function is independent of environment enumeration. Return SQL errors on allocation failure. The [brief](FEATURE.md) defines the SQL surface.
