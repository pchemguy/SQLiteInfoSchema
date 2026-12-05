# Architecture

SQLite Info Schema reads the engine's metadata on the calling connection. SQLite owns the catalog, PRAGMA inventories, transactions, and authorization policy. The extension adds a virtual table interface and an optional private schema with views over local instances of that interface.

## Build and connection initialization

Both build hooks stage [infoschema.c](../../src/infoschema.c) with `SQLITE_ENABLE_INFOSCHEMA` and use the generated `sqlite3ExtraAutoExtInit(db)` dispatcher. The `SQLITE_EXTRA_AUTOEXT` hook calls the dispatcher during connection initialization. Its Info Schema entry, `sqlite3InfoschemaInit(db)`, delegates to `infoschemaInit(db)`. See [repository layout](layout.md#build-inputs-and-outputs) for MSVC and GCC source selection and outputs.

The initializer registers the `infoschema_helper` module, then three `SQLITE_DIRECTONLY` arities of `isa`. Only after registration succeeds does it evaluate automatic activation. The build define `SQLITE_OMIT_INFOSCHEMA_AUTOACTIVATE` removes the startup path. A nonempty process variable `OMIT_INFOSCHEMA_AUTOACTIVATE` skips startup activation on the connection being opened. Initialization returns the first failure to the dispatcher.

## Reflection paths

| Client entry point | Provider | Data source |
| --- | --- | --- |
| `infoschema_helper([schema])` | Eponymous full catalog | The selected schema's `sqlite_schema` |
| Named full or typed catalog | Schema-aware `infoschema_helper` instance | The selected schema's `sqlite_schema` |
| Companion table and view helpers | Token-associated schema-aware `infoschema_helper` instances | Table-list metadata joined to the selected schema's `sqlite_schema` |
| Named inventory | Fixed-source `infoschema_helper` instance | One native connection or build PRAGMA |
| Named statistics | Schema-aware `infoschema_helper` instance | Selected schema's headers, journal mode and catalog, plus SQLite identity and native inventories |
| Companion view | Local named instance with a fixed source selection | The same providers, with the view's projection and ordering |

The shared constructor declares each provider and marks it `SQLITE_VTAB_INNOCUOUS`. Stored views and triggers can read these providers with `trusted_schema` on or off. Persistent SQL can use a named instance in its own schema. Each companion view resolves its source within the companion schema. Underlying catalog and PRAGMA statements execute with the calling connection's authorizer.

Each virtual table retains its SQLite handle, immutable definition and, where applicable, the creation default for its schema argument. Each cursor owns its result statement. Schema-aware cursors select and quote the schema per scan. Native inventories execute their PRAGMA directly. Companion statistics compose native measurements with row counts from their local catalog helpers. An independent stats provider derives those counts from the effective schema's catalog. Independent cursors have independent statements and positions.

## Companion lifecycle

Manual activation and startup call the same activator. It validates the naming inputs, reads native `PRAGMA database_list`, and compares the saved ownership-marked catalog view definition with the attached schema's stored SQL. A valid call on the owned companion is a no-op. Explicit `DETACH DATABASE` allows a later valid call to create another companion.

For a new companion, activation attaches a private, writable in-memory database, creates its local config table and fifteen named instances, then creates the fourteen views. Connection client data records the alias and ownership marker after success. Fourteen of the instances back public views. The individual column helper runs native `table_xinfo` for a selected schema and table on the caller connection. The table and view column listings join the corresponding companion catalog provider to that individual column helper. The stats helper uses that marker to count catalog rows through the helpers in the owned companion. The companion's table, view, and index helpers use the same marker to read the setting from their own config table while scanning the effective target catalog. In the amalgamation, URI handling is temporarily enabled for the private memory attach, and only the new attachment's B-tree is finalized when a caller transaction is already open. This preserves the caller's transaction and savepoints. On failure after attach, activation attempts to detach the incomplete database and reports any cleanup failure with the original error.

The [component decomposition](DECOMPOSITION.md) assigns statement and memory ownership. The [specification](SPEC.md) defines observable success, failure and ordering behavior.
