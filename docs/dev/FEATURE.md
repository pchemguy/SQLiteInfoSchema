# Process environment inventory

A build with environment inspection enabled lets a SQL user inspect the host process's environment from the same connection as the existing [Info Schema inventories](PROJECT.md). Each scan reads the process environment and exposes one row per variable, with its name and formatted value. The inventory is read-only.

## SQL interface

The eponymous-only virtual table `infoschema_environ` and the public view `information_schema.environ` both expose `(name, value)` in that order. Both columns contain SQLite TEXT. The helper name is fixed. The view follows the existing activation, attachment and suffix rules. For example, fresh activation with `isa('meta', '_info')` creates `meta.environ_info`.

```sql
SELECT name, value
FROM information_schema.environ
WHERE name = 'INFOSCHEMA_DEMO';
```

## Value formatting

Use `PATH_LIST_SEP` for the target platform. It is a semicolon on Windows and a colon elsewhere. Apply the rule to every variable, including values such as URLs that happen to contain the separator. Return the original text when the separator is absent. Otherwise split on every occurrence and return a valid JSON array of strings in input order.

Preserve empty elements, duplicates and whitespace. Escape quotes, backslashes and control characters according to JSON rules. An empty value remains the empty string.

| Target | Example input | Example result |
| --- | --- | --- |
| Windows | `C:\one;;D:\two;` | `["C:\\one","","D:\\two",""]` |
| Other | `:one:two:one` | `["","one","two","one"]` |
| Other | `https://example.org` | `["https","//example.org"]` |
| Either | `a=b` | `a=b` |

## Build and access

Compile the environment-specific declarations in the embedded header and the corresponding implementation in the body of `src/infoschema.c` under the same guard.

```c
#if defined(SQLITE_ENABLE_ENVIRON) && SQLITE_ENABLE_ENVIRON != 0
```

The undefined and zero builds omit the helper, view, registration and enumeration dependencies. A nonzero definition enables them in both loadable and bundled builds. The existing inventories and the startup settings used by activation retain their current behavior.

The module must declare `SQLITE_VTAB_INNOCUOUS` so the public view works with `trusted_schema=OFF`. This permits stored views and triggers to read process environment values, including any credentials present. Document this consequence alongside the build switch. Use synthetic variables in examples and tests.

## Verification

Check undefined, zero and nonzero builds. Verify matching helper and view results under both trust settings, custom activation and reactivation after DETACH, the platform separators, empty fields, JSON escaping and independent scans. Check that a fresh scan observes a completed environment change. Use isolated test processes for environment changes and restrict assertions and diagnostic output to controlled fixtures.
