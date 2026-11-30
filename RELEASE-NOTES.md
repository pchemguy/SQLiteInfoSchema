SQLite Info Schema v0.2.0 adds five connection and build inventories alongside `funcs`.

- `databases` lists the main, temporary and attached databases visible to the caller. `colls`, `mods` and `pragmas` expose the collation, module and PRAGMA registries.
- `comps` splits each compile option at its first equals sign and preserves the complete text suffix.
- All six shortcuts matched their native queries in a 21-test GCC/Conda run. Two shell handles also confirmed that attachments and newly registered PRAGMA modules stay local to the connection. Native Windows execution remains unverified.

Download `infoschema.c` and its SHA-256 checksum, or use the tagged repository for the MSVC and GCC build instructions.
