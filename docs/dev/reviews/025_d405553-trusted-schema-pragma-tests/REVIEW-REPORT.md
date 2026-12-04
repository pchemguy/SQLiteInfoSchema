# Native PRAGMA view behavior review

Campaign `025_d405553` opened at `d405553ca677effc9f1a40939093f8eea8bb1cef` on `revision/025_d405553-trusted-schema-pragma-tests` with `main` as its integration target. The scope is a dedicated test for native PRAGMAs and table-valued PRAGMAs in an attached in-memory schema, plus documentation and an overlap review.

## R-001. The trust setting applies when reading these views

The proposed matrix asks for creation failure with `trusted_schema=1` and creation success with `trusted_schema=0`. The unquoted alias `information-schema` produces a syntax error with either setting. Use the quoted schema name `"information-schema"` to test trust behavior.

An isolated Python probe ran SQLite 3.53.1, source ID `2026-05-05 10:34:17 c88b22011a54b4f6fbd149e9f8e4de77658ce58143a1af0e3785e4e6475127e9`. It opened a blank in-memory main database and explicitly attached another in-memory database for each case. Both `trusted_schema` assignments succeeded and read back the requested value.

The probe checked all sixteen names at both view creation settings.

| Operation | `trusted_schema=1` | `trusted_schema=0` |
| --- | --- | --- |
| Native `PRAGMA name` | Succeeds | Succeeds |
| Top-level `SELECT * FROM pragma_name` | Succeeds | Succeeds |
| `CREATE VIEW "information-schema".name AS SELECT * FROM pragma_name` | Succeeds | Succeeds |
| Query the stored view, regardless of its creation setting | Succeeds | Fails with `unsafe use of virtual table "pragma_name"` |

For each view, setting trust back to 1 after the rejected read restored access. This establishes that the restriction is evaluated at read time. Tests should consume the results, including the empty rows normal for some argument-less PRAGMAs on a blank database. See the [SQLite trusted schema documentation](https://www.sqlite.org/pragma.html#pragma_trusted_schema).

**Disposition.** The requested creation assertions conflict with the observed behavior. The [revision plan](REVISION-PLAN.md) proposes testing creation and reads separately. The probe used the locally installed SQLite runtime. The repository's custom runtime remains a required verification target for the proposed module.

## Existing coverage

- `test_activation.py` exercises the product companion views and separately rejects `isa()` inside schema objects because the function is DIRECTONLY.
- `test_catalog.py` checks the extension's innocuous `pragma_schema` provider inside stored views under both trust settings.
- `test_surface.py` checks the supported product views and stored consumers.
- Inventory and statistics tests use native PRAGMAs as reference inputs. They do not compare this complete native view trust matrix.

Each existing test protects behavior distinct from the proposed baseline demonstration. Retain them.
