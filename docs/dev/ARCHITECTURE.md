# Architecture

The host loads the SQLite extension or compiles its core entry point into SQLite. Initialization registers the activation function on that database handle. Both startup activation and SQL activation use the same routine.

An activation attaches a private in-memory database and creates the public views. Each view reads an unqualified eponymous-only module registered on the same connection. View names are materialized from fixed-width SQL templates. Module names are fixed. SELECT templates that read another inventory resolve the schema and suffix for the current connection when a scan starts. Literal references to main.sqlite_schema always inspect main.

A shared read-only virtual table implementation holds one descriptor per inventory. Each scan prepares a separate SQLite statement on the caller's connection and streams its columns without converting their values. This preserves current connection registrations, transaction visibility and NULL values. Innocuous helpers allow stored views under trusted_schema=OFF. Activation changes connection state and is direct-only.

[Project brief](PROJECT.md) · [Component interfaces](DECOMPOSITION.md)
