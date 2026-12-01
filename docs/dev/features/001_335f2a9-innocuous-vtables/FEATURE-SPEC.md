# Stored access to reflection metadata

The [brief](FEATURE.md) and [component design](FEATURE_DECOMPOSITION.md) apply to the existing public shortcuts in the [SQL reference](../../spec/shortcuts.md).

| Requirement | Observable result |
| --- | --- |
| FS-1. Configure each table | The shared `xConnect` calls `sqlite3_vtab_config(db, SQLITE_VTAB_INNOCUOUS)` once per successful connection of a table instance. A failing configuration propagates its SQLite result and publishes no table wrapper. |
| FS-2. Persistent views and triggers | On a newly reopened file, with `PRAGMA trusted_schema` explicitly set to either `OFF` or `ON`, each stored view returns its shortcut’s direct rows. Firing a persistent trigger can read that shortcut and store the resulting rows in a caller-created table. Values, types, multiplicity and specified ordering follow the reference query on the executing connection. |
| FS-3. Attached companion views | When the application manually attaches `:memory:` as `info_schema`, a view defined there may read a public shortcut by its unqualified name. Engine and connection registries reflect the calling handle. Main-schema catalog listings continue to reflect `main`. |
| FS-4. Ownership and authorization | Registration uses the supplied database handle. A fresh connection acquires no application schema objects or attachments from Info Schema. The caller chooses its trust setting, databases and registrations. A denied backing read fails at the SQL caller and a subsequent allowed scan recovers. |
| FS-5. SQL compatibility | All eleven tables retain the zero-argument, read-only, eponymous-only interface. The SQL definitions own projections, including splitting a compile option at the first equals sign. A controlled TEMP source remains usable by the existing parsing regression. |

The virtual-table option applies to each public Info Schema module. SQLite resolves the module's separately prepared SQL on the caller's connection. Applications that supply replacement functions or substitute backing objects determine what code a metadata read may invoke. The three data domains are engine metadata, non-schema database metadata and schema metadata. Future creation of an in-memory companion schema is outside this release.
