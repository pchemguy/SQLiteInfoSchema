# SQLite binary path

A user with an open connection can identify the binary that contains its SQLite engine. This helps distinguish the SQLite library used by a GUI or Python process from another copy installed on the same machine. A shell with SQLite linked into it can report the shell executable. A host that embeds SQLite in a module can report that module.

## SQL interface

```sql
SELECT infoschema_sqlite_path();

SELECT value
FROM information_schema.stats
WHERE name = 'sqlite_path';
```

With `SQLITE_ENABLE_ENVIRON` defined and nonzero, register the zero-argument scalar with `SQLITE_INNOCUOUS`. Stored SQL can read the binary location even with `trusted_schema=OFF`. Report one path as SQLite TEXT. Keep it a single string even if it contains a drive colon or a path-list separator.

The [stats inventory](../../../../src/infoschema.c) keeps its existing `name, value` columns. Place the guarded measurement immediately after `sqlite_version` and before `source_id` in the helper query.

```c
#if defined(SQLITE_ENABLE_ENVIRON) && SQLITE_ENABLE_ENVIRON != 0
            "UNION ALL SELECT 'sqlite_path',        infoschema_sqlite_path()\n"
#endif
```

Both `infoschema_stats` and the attached view expose the same measurement. Normal schema and suffix rules apply. No additional view, build flag or runtime setting is needed. With the switch undefined or zero, omit the scalar, measurement and platform lookup dependencies. Preserve the original order of the remaining measurements and the existing live counts.

## Identifying the engine

- In a loadable build, use the address of the SQLite API table supplied as `pApi` to `sqlite3_infoschema_init` for that connection. The extension binary's own path would identify the wrong image. Preserve the association across later loads by other SQLite instances.
- In an amalgamated build, use a static object in the same image as the SQLite engine. Keep path declarations and routines after the environment code inside the guarded embedded header and implementation blocks of [infoschema.c](../../../../src/infoschema.c). Guard registration and the SQL addition as well.
- On Windows, locate the module by address with `GetModuleHandleExW`, then obtain the full, untruncated name with `GetModuleFileNameW` and convert to UTF-8. On Linux, macOS and BSD targets providing `dladdr`, use the loader's `dli_fname`.
- Preserve the loader's spelling, including relative paths. Do not resolve symlinks, search for a library by filename or use `/proc/self/exe`. The process executable is a valid result only when it contains the engine.

## Registration and availability

Register the scalar at successful extension initialization, alongside `isa()`. It then works before manual activation and after `DETACH`. The public view still requires activation. If the platform cannot supply a usable path, return SQL NULL and keep the second row. An unavailable path should leave the connection and every other statistic usable. Allocation failures remain SQLite errors.

## Verification

Compare the scalar, direct inventory and public view against the known host image. Include a separate extension file, a bundled engine, more than one SQLite image in a process, custom names, reactivation, both trust settings and the unavailable-path case. Check the scalar's arity and flags, the second position in a direct scan, and the unchanged surface in disabled builds. Keep the [reference SQL](../../../ai-logs/reflection/info_schema_fixed_sqlite.sql) runnable on stock SQLite. Test the optional row independently and compare the remaining rows with the reference on the same connection.
