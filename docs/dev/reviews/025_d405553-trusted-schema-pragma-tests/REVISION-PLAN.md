# Native PRAGMA trust test revision plan

Campaign `025_d405553` starts at `d405553ca677effc9f1a40939093f8eea8bb1cef`. The working branch is `revision/025_d405553-trusted-schema-pragma-tests` and the target is `main`.

## A-001. Add the complete native baseline matrix

Use the observed expectations accepted by the maintainer in [R-001](REVIEW-REPORT.md#r-001-the-trust-setting-applies-when-reading-these-views).

Add `infoschema/tests/test_trusted_schema_pragmas.py`. Use the fixture that disables automatic activation and verifies the custom SQLite library. Open a blank in-memory main for each case and attach a distinct in-memory database named `"information-schema"`. Check both `PRAGMA trusted_schema` assignments and their readback. Retain the requested no-argument queries for the complete list.

| PRAGMAs |
| --- |
| `application_id`, `collation_list`, `compile_options`, `database_list` |
| `foreign_key_list`, `function_list`, `index_info`, `index_list` |
| `index_xinfo`, `journal_mode`, `module_list`, `pragma_list` |
| `table_info`, `table_list`, `table_xinfo`, `user_version` |

For every name, run the native PRAGMA and its top-level table-valued query with both trust settings. Create an attached-schema view under each setting and consume it under both query settings. Expect both creations to succeed, trusted reads to succeed, and untrusted reads to report the particular unsafe virtual table. Confirm a subsequent trusted read succeeds. Keep the existing extension tests because they verify the supported providers and activation controls.

## A-002. Explain the test and verify the suite

After A-001, link the module from the project documentation. Explain why creating a view over a table-valued PRAGMA cannot establish that the view is usable with trusted schema disabled. Relate the demonstration to the extension's innocuous providers without changing product behavior.

Run the dedicated module and the regression suite against the project's custom SQLite runtime. Record the runtime source ID and the checks that ran. Verify both the new module and retained product coverage before integration.
