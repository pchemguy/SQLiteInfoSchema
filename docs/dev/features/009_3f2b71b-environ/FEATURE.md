# Process environment inventory

A build with environment inspection enabled lets a SQL user inspect the host process's environment from the same connection as the existing [Info Schema inventories](../../PROJECT.md). Each scan reads the process environment and exposes one row per variable, with its name and formatted value. The inventory is read-only.

## SQL interface

The eponymous-only virtual table `infoschema_environ` and the public view `information_schema.environ` both expose `(name, value)` in that order. Both columns contain SQLite TEXT. The helper name is fixed. The view follows the existing activation, attachment and suffix rules. For example, fresh activation with `isa('meta', '_info')` creates `meta.environ_info`.

```sql
SELECT name, value
FROM information_schema.environ
WHERE name = 'INFOSCHEMA_DEMO';
```

## Value formatting

The goal is to make ordinary path lists easy to inspect. Use `PATH_LIST_SEP` for the target platform, a semicolon on Windows and a colon elsewhere. Apply the same rule to every variable. If the separator is absent, return the original text, including an empty string or any surrounding quotes.

When the value contains a separator, return a JSON array of strings.

1. Split at every separator. Discard empty and space-only elements, including those at either end. Keep the original order and duplicates. If every element is discarded, return `[]`.
2. Treat a matching pair of outer double quotes as the JSON string delimiters. Ignore spaces outside that pair, preserve spaces within a path and discard quoted empty or space-only elements.
3. Escape embedded double quotes once. Treat a quote immediately preceded by a backslash as already escaped. Encode literal path backslashes and control characters according to JSON rules.

A single surviving element still produces an array. Unusual input may lose information during formatting. The result must remain valid JSON whenever a value is split.

| Target | Example input | Example result |
| --- | --- | --- |
| Windows | `"C:\Program Files\bin";;  ;D:\tools;` | `["C:\\Program Files\\bin","D:\\tools"]` |
| Other | `:/usr/bin:  :"/opt/My Tools":/usr/bin:` | `["/usr/bin","/opt/My Tools","/usr/bin"]` |
| Other | `a"b:c\"d` | `["a\"b","c\"d"]` |
| Windows | `;  ;"";;` | `[]` |
| Other | `::"/opt/tools":` | `["/opt/tools"]` |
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

Check undefined, zero and nonzero builds. Verify matching helper and view results under both trust settings, custom activation and reactivation after DETACH, the platform separators and independent scans. Parse the JSON and compare the decoded strings for quoted paths, adjacent separators, empty and space-only fields, embedded quotes with and without a preceding backslash, and literal path backslashes. Include lists with zero or one surviving element and unsplit empty text. Check that a fresh scan observes a completed environment change. Use isolated test processes for environment changes and restrict assertions and diagnostic output to controlled fixtures.
