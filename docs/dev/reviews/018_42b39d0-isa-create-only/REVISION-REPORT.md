# Create-only InfoSchema activation

Campaign `018_42b39d0` started at `42b39d0aac03c063a13b7020e79786131da7c6b8` and opened at `57587c130fc9ea376243e08817b5ad101410f1bb`. The working branch is `revision/018_42b39d0-isa-create-only`. The integration target is `main`.

| Action | Result |
| --- | --- |
| V-001 | The [SQL contract](../../SPEC.md#information-schema-activation) and supporting design describe create-only activation. The [README](../../../../README.md#activate-the-information-schema) shows explicit detach and recreation. |
| V-002 | `isa` validates arguments first. A present owned companion makes valid calls return zero without changing its attachment or views. The creation path no longer stores preferences or recognizes a reset alias. The existing ownership check and cleanup of incomplete creation remain in use. |
| V-003 | SQLite 3.55.0 Linux builds with automatic activation enabled and compiled out each passed all 149 pytest tests from both suite entry points. DB Browser for SQLite 3.13.1's Execute SQL worker and result loader were tested headlessly against the default build with writable databases. |

In DB Browser, `isa('metadata', 'app_')` returned zero with the original companion still attached. Both `'is'` and `'NULL'` failed alias validation. Explicit SQLite detach then permitted custom activation. A fresh connection with automatic activation disabled could also create that custom companion on its first call. In both scenarios the client created a table, found it through the custom view, committed the write, and the SQLite CLI confirmed it after reopening.

Windows-native execution was outside this verification run.
