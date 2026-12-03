# Revision report for catalog query arguments

- Campaign `014_f624647` started at `f62464749404e658556bd36de16342d582874ec5`.
- Working branch `revision/014_f624647-catalog-query-arguments` returns to `main`.
- The [revision plan](REVISION-PLAN.md) records the approved scope.

## V-001. Specify query arguments

The maintainer accepted the published specification by directing implementation after review. The preparation merge `6e260b1cb76addca7dd9a00caf11d7ced75e4ae6` was verified on `main`. The revision branch incorporated that merge at `e33ee68ef595674ab4382c78ffede891a3bb8c66`.

## V-002. Implement query arguments

The existing `pragma_schema` registration serves eponymous queries and the companion's named instance. A hidden schema argument selects the catalog per cursor. Named instances retain their creation defaults, and the companion main view still reads `main`. The five visible catalog columns and source rowids are preserved.

The catalog and activation tests passed on Linux with SQLite 3.55.0 in both builds. Each build passed 47 focused tests, including bound and correlated arguments, quoted names, default precedence, invalid input, interleaved cursors and both trust settings. The builds used the project's local hook with GCC harness `9bf8ac2` and SQLite source `c3918d75e99ade0aaa3aa76d8e24798eff52e6ba2ec29c733d57085007399fae`.

## V-003. Document and verify both query forms

The [README](../../../../README.md#main-schema-catalog) shows the direct module call, the companion call, and how creation defaults apply to named tables.

All 117 tests passed on Linux with automatic activation enabled. All 117 passed again with automatic activation compiled out. Both runs verified the loaded custom SQLite library, executed the README examples and exercised the native callback tests. Windows builds were outside this verification run.
