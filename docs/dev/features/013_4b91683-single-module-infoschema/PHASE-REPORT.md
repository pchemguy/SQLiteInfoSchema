# Phase 10 review

The catalog stage adds the named read-only `pragma_schema` module and uses its fixed `_catalog` instance for the companion main catalog view. The existing `is__*` shortcuts remain registered. Catalog projections, native rowids, ordering, aliases, view prefixes, trust settings and the shared activation lifecycle retain their contracts.

Reviewed the combined registration, argument parsing and identifier quoting, cursor lifetime, ownership marker, DDL ordering, transaction and savepoint handling, read-only startup and failure cleanup. Regression coverage includes SQLite authorizer denials and recovery. A shell query with `trusted_schema=OFF` confirmed that activating `metadata` with prefix `custom_` produced `custom_main_schema` over `_catalog`, with exactly one module registration named `pragma_schema`.

## Verification

The runtime candidate was `517be1e1d8ea2781045a97ab5a8f7e38d52e5968`. The built shell and mapped library were checked using the project's pytest fixtures. SQLite source ID was `2026-12-03 00:45:56 80dc324fad7ab5c5ca11d30d8aaaeac8bca1e2741b4cf277984d310832a67b46`.

| Build | Repository root | From infoschema | Without root README |
| --- | --- | --- | --- |
| Linux GCC with Python 3.13, automatic activation | 114 passed | 114 passed | 113 passed, README test skipped |
| Linux GCC with Python 3.13, activation compiled out | 114 passed | 114 passed | 113 passed, README test skipped |
| Windows x64 MSVC with Conda Python 3.14, automatic activation | 114 passed | 114 passed | 113 passed, README test skipped |
| Windows x64 MSVC with Conda Python 3.14, activation compiled out | 114 passed | 114 passed | 113 passed, README test skipped |

[Windows Actions evidence](https://github.com/pchemguy/SQLiteInfoSchema/actions/runs/47053667062) · [Milestone 10.1](10.1.md)

The v0.12.0 source and checksum were staged and checked against the tested source. Publication follows verified integration.

## TODO

None.
