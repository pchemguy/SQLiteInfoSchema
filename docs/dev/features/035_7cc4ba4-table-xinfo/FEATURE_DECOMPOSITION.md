# Companion table column metadata design

The companion creates a thirteenth named virtual table, `"~table_xinfo"`, through the existing `infoschema_helper` registration. Activation uses the same creation transaction and cleanup as the other helpers. The existing virtual-table module and innocuous declaration apply to the new source.

The source adds two hidden input columns in schema, table order. Its planner passes usable equality constraints in that order and waits for correlated inputs when needed. The existing schema-selector path resolves the target database. The table input requires SQL text and can contain quotes. C quotes the schema as an identifier and the table as a literal in the native PRAGMA. The cursor exposes the seven native result columns and retains the effective arguments for the hidden columns until the scan resets.

SQLite continues to own column metadata, ordering, types, and authorization. The source uses the existing prepared-statement cursor lifecycle. Companion visibility settings apply to the catalog listings, while this helper reads column metadata directly. The public projection and prefix rules for the twelve views stay as defined in the current specification.
