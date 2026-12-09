# Keep inventory PRAGMA lookups in main

Revision 006 starts from main at 8370820 and returns to main. It addresses [issue 24](https://github.com/pchemguy/SQLiteInfoSchema/issues/24) and finding F-005 from the SQL coverage review.

- [x] A-001 — Pass the literal schema argument 'main' to both table_xinfo calls and to index_list, index_xinfo and foreign_key_list in the canonical SQL and corresponding C templates. Remove both expected-failure markers. Verify the 16 TEMP-shadowing cases and the complete pytest suite in loadable and bundled builds.
