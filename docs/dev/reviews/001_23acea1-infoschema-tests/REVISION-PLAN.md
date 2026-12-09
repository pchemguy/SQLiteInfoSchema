# Relocate the Info Schema test suite

Campaign 001_23acea1-infoschema-tests starts from main at 23acea1cdd22f22af0111a2dec94e6f6b5770624 and returns to main. The maintainer selected infoschema/tests as the destination for the existing pytest suite.

- A-001. Move the test modules, shared fixture and schema together. Update the reference SQL lookup and current usage and layout documentation. Verify that pytest discovers the same cases and that they pass through the nested configuration from both the repository root and the infoschema directory.
