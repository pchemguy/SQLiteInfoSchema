# Compile options and main catalog revision

Campaign `008_56aab6d` starts at `56aab6d95b239581be0b505f58b35bc77f5eceb2` (v0.9.0) on `revision/008_56aab6d-compile-options-and-main-catalog` and targets `main`. [GitHub issue #101](https://github.com/pchemguy/SQLiteInfoSchema/issues/101)

- V-001 replaces the backing SQL of `is__compile_options` with the requested `iif` projection over `pragma_compile_options`. The `compile_options` companion view continues to use that virtual table and returns `name, value` in name order. Verify flags, empty values, and suffixes containing equals signs through both SQL entry points.
- V-002 removes `WHERE name NOT GLOB 'sqlite_*'` from the mixed catalog query. Both `main_sqlite_schema` and the companion `main_schema` then include SQLite-internal catalog entries such as automatic indexes and `sqlite_sequence`, with the existing columns, source rowids, and ordering. The separate table-listing predicate and corresponding table count retain their current scope.
- Update the live SQL specification, reference queries and README. Verify persistent and attached consumers under both trust settings, test the default and compile-omitted builds, and record results before integration and release.
