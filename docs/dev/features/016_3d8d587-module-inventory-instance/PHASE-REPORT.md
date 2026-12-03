# Phase 11 review and release preparation

Phase 11 delivered an independent module inventory declaration through the existing `pragma_schema` registration and an unfiltered `modules` view backed by `_modules`. The acceptance tests compare both objects with native `PRAGMA module_list`, including `is__*` entries, and verify that the first scan adds no registry entry. The activation fixtures check both trust settings, custom aliases and prefixes, and authorized recovery after a failed declaration.

Both Linux GCC builds used SQLite 3.55.0 from source `c3918d75e99ade0aaa3aa76d8e24798eff52e6ba2ec29c733d57085007399fae`. All 131 tests passed at both pytest roots with automatic activation enabled and compiled out. Each custom shell returned `pragma_schema` and `is__modules` from the attached public view under `trusted_schema=OFF` without creating the table-valued PRAGMA registration. Native Windows verification was outside this run.

The v0.13.0 source candidate came byte-for-byte from tracked `src/infoschema.c` at `7536a07b4c297665b55cc52dc2fda0f81fbb05c0`. The naming gate passed its 38 contract vectors and the complete two-file candidate inventory. `sha256sum -c` verified the exact contents. Release publication follows the verified feature merge into `main`.

GitHub delivery evidence is in [milestone 11.1](https://github.com/pchemguy/SQLiteInfoSchema/milestone/33). The [phase review issue](https://github.com/pchemguy/SQLiteInfoSchema/issues/128) owns this checkpoint.
