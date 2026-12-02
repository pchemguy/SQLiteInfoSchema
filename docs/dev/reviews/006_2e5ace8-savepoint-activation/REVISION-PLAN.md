# Revision plan: Manual activation under a client savepoint

Campaign `006_2e5ace8` starts at `2e5ace8100a0c25215fdbcdd9b31945306c37c1e` (v0.8.1) and integrates into `main`. [GitHub issue #88](https://github.com/pchemguy/SQLiteInfoSchema/issues/88)

DB Browser’s read/write Execute SQL starts a savepoint before stepping `SELECT isa()`. After the caller detaches the information schema, the activator must install a fresh, private companion without ending or committing the caller’s transaction. A rollback must retain a usable companion, consistent with SQLite’s connection-local ATTACH semantics. Keep the existing guard on replacing or detaching an owned schema within a transaction.

V-001 covers the activator, the SQL contract and a pytest regression for both release and rollback. Verify rollback of unrelated main writes, preserved authorizer behavior and both opt-outs. Publish the repair as v0.8.2 after integrated verification.
