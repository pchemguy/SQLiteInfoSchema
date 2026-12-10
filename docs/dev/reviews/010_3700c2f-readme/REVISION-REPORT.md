# README verification

[A-001](REVISION-PLAN.md) is complete. The [README](../../../../README.md) now covers the optional native inventory from discovery through activation, value formatting, access by stored SQL, build configuration, tests and C callback ownership. The existing headings and two-part view reference remain intact.

The [released source](https://github.com/pchemguy/SQLiteInfoSchema/tree/v0.4.0) and [current baseline](https://github.com/pchemguy/SQLiteInfoSchema/tree/3700c2f899e579d9de40074eff25c9bd97fedc57) produced identical preprocessed C on Linux with the macro omitted and with it set to 1. The Windows scripts changed after release. The current wrapper sets the switch to 1 and the hook passes it only for that exact value. The documented alternative matches all wrapper assignments except that switch. This was a script comparison. Native MSVC execution was unavailable.

## Linux checks

Four temporary pytest checks exercised the seven SQL blocks, activation and reattachment, column names and order for every view and helper, and README links to local files and headings. The tests used a synthetic environment value. The reference matched 18 views with the feature off and 19 with it on. Suppressing startup left the helper unregistered until activation. After detachment the enabled helper still read the synthetic value.

| SQLite runtime | Repository suite with feature on | Repository suite with feature off | Additional README checks per build |
| --- | --- | --- | --- |
| 3.46.1, loadable | 116 passed | 114 passed, 2 skipped | 4 passed |
| 3.50.4, bundled | 116 passed | 114 passed, 2 skipped | 4 passed |

Only the enabled-only trust cases skipped. The documentation changes leave the source, build scripts, tests, version and closed campaigns untouched. The [plan commit](https://github.com/pchemguy/SQLiteInfoSchema/commit/b4d26ffe28502c2b70c8f4b26b2da8cae49ba99a) precedes this action on the revision branch. The integration target is `main`.
