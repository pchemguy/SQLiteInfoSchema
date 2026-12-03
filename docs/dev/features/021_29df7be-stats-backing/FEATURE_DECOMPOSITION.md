# Stats cursor and measurement sources

The existing named module owns the stats declaration and hidden schema input. Resolve schema arguments through the shared catalog path. Collect the sixteen results in cursor-local storage at each scan so nested scans can select independent schemas. Read qualified native scalar PRAGMAs and count native inventory results. Count catalog objects in a qualified catalog query using the existing typed listing filters. Propagate SQLite errors and clean up statements and cursor state on failure.
