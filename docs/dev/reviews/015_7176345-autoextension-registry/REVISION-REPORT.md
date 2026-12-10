# Autoextension registry verification

Revision 015 completes [A-001](REVISION-PLAN.md) on `revision/015_7176345-autoextension-registry` for integration into `main`. The [scope commit](https://github.com/pchemguy/SQLiteInfoSchema/commit/f686e199612b131b29ecb614b8fec82f348a7d80) includes the maintainer's [build ordering fix](https://github.com/pchemguy/SQLiteInfoSchema/commit/c84c13fbb4f92e55e134b74e441d54c7621a0d63) unchanged.

The [generator](../../../../tool/patch_sqlite_misc_autoext.tcl) emits guarded JSON fragments and assembles them into one C string macro. Incremental generation preserves the original guard spelling, including underscores following digits. The [view](../../../../src/infoschema.c) uses the existing activation path without registering a helper. The [README](../../../../README.md#autoexts-optional) and project references distinguish this compile-time inventory from live connection state.

## Checks on Linux

- The [dispatcher probe](../../../../infoschema/tests/test_autoexts.py) compared strict JSON with actual calls for all eight subsets of three test initializers. It covered zero-valued definitions, the empty set, duplicate inputs and reordered passes. Before the guard fix, a later pass changed JSON2_TEXT to JSON2TEXT. Repeated output now matches byte for byte.
- SQLite 3.50.4 with the generated dispatcher before Info Schema returned just `infoschema` in a single-extension build. The mixed test core enabled CSV at zero, Decimal and Info Schema, with Compress undefined. CSV and Decimal used test initializers. The view returned `csv`, `decimal` and `infoschema` in order.
- Ran pytest with bundled SQLite 3.50.4 and loadable Info Schema on SQLite 3.46.1, each with startup activation compiled in and out, and environment access on and off. All four environment-enabled runs passed 133 tests each. Each of the other four runs passed 130 and skipped three environment-specific cases. Both trust settings, helper counts, failed view creation and retry, custom names and reactivation passed.
- GCC compiled the standalone source as loadable and core code with C11, -Wall, -Wextra and -Werror. Separate builds verified undefined and empty registries and preserved literal `information_schema` and `aa__demo` entries under custom naming.
- DB Browser for SQLite 3.13.1 and SQLiteStudio / Letos 4.0.4 loaded the same mixed core with automatic activation. In both clients the table test returned (42, 'q') and the registry query returned the three expected names. DB Browser created the in-memory table through its dialog, returned NULL from a separate SELECT isa() after DETACH, retained all 20 views after reverting an edit, and showed the attachment in PRAGMA database_list and the refreshed tree. Letos retained the committed row after disconnect and reconnect. It marked the join result read-only in the grid.

Windows/MSVC and macOS were unavailable. The external build harnesses have separate generator copies and were outside this revision.
