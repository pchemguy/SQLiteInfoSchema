# Architecture

The host loads the SQLite extension or compiles its core entry point into SQLite. Initialization registers the activation function on that database handle. Both startup activation and SQL activation use the same routine.

An activation attaches a private in-memory database and creates the public views. Each live view reads an unqualified eponymous-only module registered on the same connection. The optional `autoexts` view reads a single JSON5 array of dispatched and built-in extension names through `json_each`, without a separate module. View names are materialized from fixed-width SQL templates. Module names are fixed. SELECT templates that read another inventory resolve the schema and suffix for the current connection when a scan starts. Literal references to main.sqlite_schema always inspect main.

Each read-only inventory has a descriptor. Each SQL-backed scan prepares a separate SQLite statement on the caller's connection and streams its columns without converting their values. This preserves current connection registrations, transaction visibility and NULL values. Innocuous helpers allow stored views under trusted_schema=OFF. Activation changes connection state and is direct-only.

The optional environment descriptor selects a native cursor. Its module shares connection setup, innocuous configuration, planning, registration and teardown with the other helpers. Each scan copies process data independently of activation. The build switch governs access because stored SQL can read this helper even after the public attachment is detached.

In enabled builds the path scalar borrows an address in the SQLite image through function data. Bind the loadable host's API table at registration so another registration cannot change the selected image. The bundled core uses a private static anchor. The stats SELECT calls the scalar directly. Lookup follows the loader and preserves its result without executable fallback or normalization.

[Project brief](PROJECT.md) · [Component interfaces](DECOMPOSITION.md)
