# Native inventory instance design

Use the existing per-instance declaration and fixed-statement path for the four native PRAGMAs. Native collation, function and PRAGMA columns flow through the existing column callback. For compile options, project each native row into `name` and `value` by splitting the text at its first equals sign. Preserve the existing untyped declarations and copied values.

The existing activation routine creates all local backing instances before the views. The public views supply their established sort keys. The connection owns the live registry and every cursor owns its backing statement. The shared constructor supplies the innocuous flag.
