# Milestone 13.1. Database instance and view

The companion databases view now reads the local instance backed by the native database inventory. The standalone shortcut keeps its original SQL and result contract.

Both Linux SQLite 3.55.0 builds passed 153 pytest cases from both pytest roots. Checks covered declared columns, native file values and order, both trust settings, a shadowing table, attachment changes on one of two connections, denied native reads, and failure and retry during companion creation. The named inventory test failed on the revision 018 build before the selector was added.

[Delivery milestone #39](https://github.com/pchemguy/SQLiteInfoSchema/milestone/39)
