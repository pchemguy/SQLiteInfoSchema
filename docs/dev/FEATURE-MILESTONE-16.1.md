# Milestone 16.1 companion-only implementation

Removed the twelve shortcut registrations, their definition table and callback descriptor, the statistics module-name filter, and the activation prefix rewrite. The catalog module and companion providers continue to share the scan callbacks. The source contains zero references to the retired prefix.

Migrated active SQL callers, the README, specification, reference queries, and native C probes. The upgrade tests recreate a persistent view and trigger over a same-schema named provider and verify them on a reopened connection. Negative tests check every retired module name. A native probe registers an application module with the former prefix and verifies it contributes to the module count. The activation tests check literal prefixes including both letter cases.

All 164 pytest cases passed on Linux with SQLite 3.55.0 in both automatic and compile-time manual activation builds. Both runs exercised the custom shell and loaded library, including the native cursor, fault, and read-only probes. Native Windows verification is outstanding.
