# Use plural statistics keys

Campaign `012_2ed0bff` starts from `2ed0bff565752243f54e0d23b167dc097669ee3a` (v0.10.0) on `revision/012_2ed0bff-plural-statistics-keys` and targets `main`. [GitHub issue #105](https://github.com/pchemguy/SQLiteInfoSchema/issues/105)

## Scope

**V-001.** Rename the ten count keys in the `name` column of `is__stats`. The companion `stats` view, including prefixed instances, reads these names from the virtual table.

| Current key | Revised key |
| --- | --- |
| `database_count` | `databases` |
| `function_count` | `functions_distinct` |
| `collation_count` | `collations` |
| `module_count` | `modules` |
| `pragma_count` | `pragmas` |
| `compile_option_count` | `compile_options` |
| `table_count` | `tables` |
| `view_count` | `views` |
| `index_count` | `indexes` |
| `trigger_count` | `triggers` |

Keep the sixteen-row sequence, `name` and `value` columns, count sources, and result types. `functions_distinct` continues to count distinct function names. The old key spellings are retired.

**V-002.** Update the current SQL specification and reference, documentation examples, and affected tests. Include the rename mapping in the release notes so callers can update key filters and lookups.

## Verification

Check the exact sixteen-key sequence and verify the ten count values against their existing sources. Exercise key filters on the virtual table and the default and prefixed companion views. Verify that old keys return no rows and run the existing custom SQLite build matrix before integration.

The opening checkpoint ends after publication of this plan. Implementation is pending.
