# SQL surface coverage review

Review main at 3d8fd37. Treat the 18 inventories as one SQL interface with two entry points per inventory. Inspect the reference queries, published view reference, C declarations, schema fixture and assertions together. Check which behaviors have independently specified expected results, which inputs can distinguish common SQL mistakes, and which ordering, scoping, error and cursor behaviors are observable to callers.

Run selected probes against both Linux SQLite builds. Record findings by inventory family, extend pytest for the accepted gaps, and verify the full suite in both modes. Keep reproducible discrepancies between the published main-catalog contract and reference SQL visible. Production query changes are outside this test review.
