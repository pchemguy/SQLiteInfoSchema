# Specification conformance review

## Current gate

**Ready for human review.** Revision 7 covers the catalog query argument proposal.

## Original preparation gate

**Ready for human review.** The system specification and its SQL reference conform to the accepted brief, architecture, and component decomposition. Both review findings are resolved. Planning requires the maintainer's acceptance of this specification.

## Reviewed documents

| Document | Reviewed Git blob |
| --- | --- |
| [SPEC.md](SPEC.md) | `0a3f617c68818c3c446afdf9a2a36b6bacbc7654` |
| [Shortcut reference queries](spec/shortcuts.md) | `83e857e632a82f9fcf12b15591ec9df563cbeb95` |
| [PROJECT.md](PROJECT.md) | `89aedf5bace992ea60e703eca451eac7cdaeb716` |
| [ARCHITECTURE.md](ARCHITECTURE.md) | `f0818ec04d8fbff4893ce9026d2aafc0736891b6` |
| [DECOMPOSITION.md](DECOMPOSITION.md), including its model and API design | `a0da40f4680076072e50f60d338c6a6c75c24d26` |

The three governing documents are present at the [published decomposition acceptance](https://github.com/pchemguy/SQLiteInfoSchema/commit/4beb14bef204b6251e55d7adc4031a6b98325356).

## Initial review

The specification author reviewed the contracts on 30 November 2026. The initial local draft blobs were `054bd96da382fedba03d23a8979bf11050345a7f` for SPEC and `2b0e7a3238164f1707df7b984c9f284319f331e6` for the SQL reference.

| Design obligation | Coverage and assessment |
| --- | --- |
| Built-in registration and SQL access | SPEC identifies the dispatcher, the sole registration site, all eleven eponymous-only names, the successful connection boundary, read-only use, and SQLite name resolution. The decomposition owns the C types and callback mapping. |
| Shortcut results | All eleven names have executable reference SQL. Four main-catalog listings preserve DDL and NULLs. Five PRAGMA lists preserve their visible columns. Two computed tables cover option splitting and the sixteen statistic keys. Scan order, ties, multiplicity, affinity, and schema scope have explicit acceptance conditions. |
| Lifetime and failure | SPEC covers independent cursors, one-based row IDs, rescans, early close, empty scans, and propagation of registration, allocation, prepare, and step errors. |
| Evidence limits | The C extension is at its initializer stub. SQL checks exercise native reference behavior. Registration on the delivered library, virtual table callbacks, injected failure paths, and statement cleanup remain implementation acceptance checks. |

| Finding | Initial observation and consequence | Disposition |
| --- | --- | --- |
| S-01 | In the `stats` reference, projecting the CTE's `value` directly caused a derived view to report a declared type of `BLOB`. A declaration check against the untyped public column would disagree even though the stored values matched. | Resolved in Revision 1. |
| S-02 | The cursor lifetime paragraph grouped restart and close together. It left the lifetime of the cursor wrapper on restart unclear and did not state the callback success code for a backing row or end-of-scan. | Resolved in Revision 1. |

## Revision 1

The specification author changed the final `stats` projection to `+value AS value`. SQLite 3.53.1 then reported an empty declared type for both columns in a view of the reference query. At a fixed registry state, all sixteen values and their storage classes matched the original projection. The revised lifecycle text separates finalizing the previous statement from releasing the cursor and specifies `SQLITE_OK` for successful row and end-of-scan callbacks. The acceptance table now states explicit registration, allocation, and query failure outcomes. The reviewed blobs above identify the corrected documents.

All eleven SQL blocks ran on SQLite 3.53.1 against an empty main database, a populated connection with temporary and attached objects, and a second independent connection. Checks compared column order, row multiplicities, sort keys, all sixteen statistics, and their three TEXT and thirteen INTEGER values with native PRAGMAs and catalog rows. Additional cases covered different main and attached journal modes and header settings, rollback of DDL, two function arities, typed and untyped comparisons, six compile-option inputs, an automatic index with NULL SQL, interleaved statements, and a denied catalog read followed by recovery. A native zero-argument eponymous module also rejected arguments, writes, and explicit creation in the reference environment.

## Revision 2. Stored-schema reflection

The five accepted feature requirements are incorporated. The reference SQL and declared types match the already delivered tables. Stored-schema access covers both trust settings, reopened handles, firing triggers, attached companion views, retained name resolution and authorization errors. Verified [SPEC.md](SPEC.md) at blob `40153719d8ba8a227cdc9e2e39cf5e96b2dac021`. [Campaign evidence](features/001_335f2a9-innocuous-vtables/README.md)

## Revision 3. Prefixed SQL names

Each prefixed name is the sole registration for its corresponding released module. Checked the full map, ordinary name resolution, stored and attached SQL and the application-managed upgrade. Removing only the eleven heading prefixes reproduces the v0.5.0 SQL reference. The reference blob is `6cffeecb1a190956a5636edfc3774bc3666ed22c`. Reviewed [SPEC.md](SPEC.md) at blob `a2b4621fd7c631a97886665a853fb76703ec10d9`. [Campaign evidence](features/002_c0633ee-is-vtable-prefix/README.md)

## Revision 4. Main schema catalog

Compared the first registration, five visible columns, catalog rowid, literal name filter, ordered main-only result, and stored use with the checked implementation and oracle. Removing the new reference block restores the v0.6.0 reference collection. The current reference blob is `c6b4497b8b4a9da7d78a78818fe430b64e907ba7`. Reviewed [SPEC.md](SPEC.md) at blob `4e1601079e762c4ea287c016d73e22927ffee73e`. [Campaign evidence](features/003_47cded7-main-sqlite-schema/README.md)

## Revision 5. Information schema activation

Compared the SQL arities, configuration, view, transaction and error rules with the custom build and the accepted feature contract. Verified the default and both opt-outs on the mapped libraries. Reviewed [SPEC.md](SPEC.md) at blob `ddcc72aa0fb800639fbdfb2dbc09e3b70dd54196`. [Campaign evidence](features/004_3359bce-information-schema-activation/README.md)

## Revision 6. Activation under a savepoint

Verified the distinction between first creation at a free alias and modification of an existing attachment. The new creation preserves the caller’s transaction and survives rollback with its view intact. Reviewed [SPEC.md](SPEC.md) at blob `6733ec084ef869a4ae09a485a69c1129a1e68e13`. [Revision evidence](reviews/006_2e5ace8-savepoint-activation/REVISION-REPORT.md)

## Revision 7. Catalog query arguments

Reviewed [SPEC.md](SPEC.md) at blob `d8010d05d8aae2e78aaa47fac04c7a4c3c4293a9` against the [project brief](PROJECT.md) at `b8859837a6dabd02280e122f1f7e89230e8a55dd`, [architecture](ARCHITECTURE.md) at `eb74c0b8e78cb4109a1029d7dcbde781a65309ae`, and [decomposition](DECOMPOSITION.md) at `4ecd8f3b4e7357ce0dbdb65eed07a70385a3921f`.

| Scope | Assessment |
| --- | --- |
| Registration and activation | The catalog now has an explicit specification separate from the eponymous-only shortcuts. Both query forms identify the same registration, and the companion still creates the local instance before its view. |
| Compatibility and errors | Creation defaults are retained for omitted query arguments. Explicit inputs, invalid values and unavailable databases have distinct outcomes. All five visible columns and rowid behavior are covered by the native-reference comparison. |
| Acceptance | The acceptance table covers both entry points, default precedence, per-cursor selection, one registration, activation opt-out and stored-view trust. Runtime conformance remains to be verified against the revised implementation. |
