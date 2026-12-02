# Main catalog prefix and modules view filter

- V-001 renames the main catalog registration and updates the companion view to use it. The registered order, unfiltered main catalog, native rowids and columns are preserved. Tests cover both trust settings, the retired name and migration of a stored view.
- V-002 applies the requested `GLOB` predicate only in the companion view. Tests compare default and custom-prefix views to the native module list and verify the full inventory remains available through the virtual table and count.

Two targeted checks failed against v0.9.1 before these changes. The default and compile-omitted GCC builds with Conda Python each passed 108 pytest cases from both pytest roots. The default and compile-omitted Windows x64 MSVC builds each passed 108 cases from both pytest roots on commit `b4d79f9`, with SQLite source `71d6acc7ce0ff1`. Without the root README, the default Linux build and both Windows builds each passed 107 with one expected skip. [Windows verification](https://github.com/pchemguy/SQLiteInfoSchema/actions/runs/46952865327)

The release filenames and checksum passed validation. A versioned test filename was rejected. The revision is ready for integration as v0.9.2.
