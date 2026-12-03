# Module inventory component design

The connected instance selects its declared schema from its creation arguments. The ordinary catalog descriptor continues to declare its five visible columns and hidden schema argument. A module inventory descriptor declares only `name TEXT` and uses the constant SQL statement `PRAGMA module_list`.

Use the existing connect, cursor, column, rowid and cleanup routines. Route inventory scans through the existing fixed-statement path and catalog scans through their existing argument path. Both descriptors use the shared constructor, which marks the virtual table innocuous. Activation installs `_modules` before it installs the local view that reads it. Attachment ownership and cleanup continue to use the main catalog view marker.
