# Candidate Info Schema header

Campaign `026_faa157c` starts at `faa157c4c6865d5b7f413bc396276160043dcf63`. The working branch is `revision/026_faa157c-candidate-infoschema-header` and the target is `main`.

## A-001. Separate the SQL definitions inside the C source

In [infoschema.c](../../../../src/infoschema.c), mark a guarded candidate for `infoschema.h` immediately after the file comment. Put the SQLite dependency, declarative catalog and PRAGMA definitions, statistics input tables, and companion SQL definitions in the candidate header. Include the type and constants those definitions need. The maintainer specified that the section must contain no routine prototypes. Keep all routines, runtime types, and loader-specific initialization below the candidate section, with the existing initializer linkage. Retain the single-file build and distribution layout.

Verify that the embedded header compiles independently, that the supported amalgamation build still discovers and calls the same initializer, and that the existing test suite passes. Check the existing non-core source path for compile regressions.
