# Main catalog prefix and modules view filter

Campaign `009_2dec40b` starts from `2dec40b48294f465fec89b50b07b2837a3bf63e7` (v0.9.1) on `revision/009_2dec40b-catalog-prefix-and-module-filter` and targets `main`. [GitHub issue #102](https://github.com/pchemguy/SQLiteInfoSchema/issues/102)

- V-001 renames `main_sqlite_schema` to `is__main_sqlite_schema` and updates the companion `main_schema` view to use it. Keep first registration, the five columns, native rowids, full main catalog scope, and scan order. Verify the direct query, the companion at both trust settings, and migration of stored SQL using the retired name.
- V-002 applies `WHERE name NOT GLOB 'is__*'` to the companion `modules` view. SQLite spells the operator `GLOB`. The predicate is case-sensitive and filters by the literal prefix. Keep the existing output name, name ordering, and live connection-local behavior. Direct `is__modules` and the statistics module count continue to report the full inventory. Check the default and custom view prefixes and both trust settings. Compare with the native module list under the same predicate.

Update the live specification, SQL reference, README migration guidance, and affected tests. Verify the custom builds before integration and release.
