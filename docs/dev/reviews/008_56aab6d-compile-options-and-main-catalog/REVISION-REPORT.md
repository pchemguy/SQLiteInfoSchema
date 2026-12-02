# Compile options and main catalog revision

V-001 adopts the requested first-equals projection with `iif` and name ordering. The existing tests cover bare flags, empty suffixes, quotes and additional equals signs through the virtual table and the companion view.

V-002 exposes the full main catalog while preserving native rowids and order. The shared fixture verifies that the automatic index retains NULL SQL, that `sqlite_sequence` is visible, and that the activated companion agrees with the direct catalog under `trusted_schema=OFF`. The table listing and its corresponding statistics still use their existing predicate.

The mixed-catalog test failed against the v0.9.0 engine before the filter removal. The updated Linux GCC builds each passed 107 tests from both pytest roots with default and compile-omitted activation. The Windows matrix is pending.
