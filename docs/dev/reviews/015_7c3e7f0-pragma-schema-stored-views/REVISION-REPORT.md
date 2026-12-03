# Revision report for direct catalog calls in stored views

Campaign `015_7c3e7f0` started from `7c3e7f027b167e77e0e4fca08f0669cfea53a3be` on `main`. Its opening commit is `850ea9e701e4fbdf0f7fc6f2ca8e6ec71a61c0d3`. [Revision plan](REVISION-PLAN.md)

## V-001. Verify the four direct forms in stored views

The new pytest case runs `pragma_schema`, `pragma_schema('')`, `pragma_schema(NULL)`, and `pragma_schema('main')` with `trusted_schema` set to `OFF` and `ON`. Each combination creates one stored view in `main` and one in a separately attached `information_schema`. Each view's complete ordered output matches `main.sqlite_schema`. The attachment is created without activation, so the views exercise the direct catalog call.

The full suite passed on both Linux SQLite 3.55.0 builds, with 125 tests passing in each. One build enables automatic activation and the other compiles it out. Windows was outside this verification run.
