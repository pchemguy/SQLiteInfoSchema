# Source comment review

| Finding | Baseline evidence and consequence | Correction and recheck |
| --- | --- | --- |
| F-01 | The opening line and embedded header leave the relationship among module, public view, descriptor and connection state implicit. A new inventory can silently return the wrong column if its declaration and SELECT differ in order. | Document the scan path, field order, template markers and lifetime of the four structures. Trace one direct and one dependent query. |
| F-02 | The callbacks from infoConnect through infoRowid have one full-scan comment. Statement ownership, rewind/first step, EOF versus error, and scan-local row IDs must be reconstructed across functions. | Describe the callback contracts at their definitions. Check repeated scans, simultaneous cursors and prepare/step failures. |
| F-03 | renderSql explains one-pass replacement but omits input validation and padding directions. readName and the startup readers do not explain defaults, byte counts or borrowed storage. | Trace shorter and maximum-width inputs, embedded NUL, and independent startup defaults against validation and tests. |
| F-04 | Activation is split across public and private SQLite interfaces. Existing inline comments mention the B-tree commit but leave the distinction between an occupied name, a remembered attachment and partially registered modules implicit. | Document ownership after ATTACH, cleanup on failure, and how fresh activation preserves the caller's savepoint in the amalgamation. |
| F-05 | The initializer and entry points do not describe the lifetime of client data, the order of startup and scalar registration, or how the loader receives diagnostics. | Trace normal initialization, suppressed startup, a second load and failed initialization through both entry points. |

The full inventory SQL was inspected as the source for these contracts. The revision covers C comments. The baseline SQL, compiled behavior, and SQLite interface declarations are the comparison controls.
