# Phase 12 review and release preparation

Phase 12 migrated the companion `collations`, `compile_options`, `functions`, and `pragmas` views to local instances backed by native PRAGMAs. The four views preserve the public columns and order. The first scans add no virtual-table registrations. The existing module inventory behavior and catalog interfaces remain covered by regressions.

Custom Linux GCC builds used SQLite 3.55.0 from source `c3918d75e99ade0aaa3aa76d8e24798eff52e6ba2ec29c733d57085007399fae`. All 140 tests passed at both pytest roots with automatic activation enabled and compiled out. Both shells read all four views under `trusted_schema=OFF` and showed zero entries for the four table-valued wrappers. Native Windows verification was outside this run.

The v0.14.0 candidate is the byte-for-byte tracked source at `8df48ea5df83a78a038f5816187becf3aeab56ce` and its SHA-256 checksum. The naming gate passed its 38 contract vectors and the two-file inventory. `sha256sum -c` verified the contents. Release publication follows the verified feature merge.

GitHub delivery evidence is in [milestone 12.1](https://github.com/pchemguy/SQLiteInfoSchema/milestone/36). The [phase review issue](https://github.com/pchemguy/SQLiteInfoSchema/issues/141) owns this checkpoint.
