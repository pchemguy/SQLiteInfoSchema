# Review of the activation specification

## Current gate

**Ready for delivery planning.** Reviewed [FEATURE-SPEC.md](FEATURE-SPEC.md), blob `15aeb378731e35af8687acf6affaf160850b8343`, against the [approved brief](FEATURE.md) (`64c0b2acccab6d436e4cc2258fba64d4538bbb9b`), [architecture](FEATURE_ARCHITECTURE.md) (`7828bca28cb21e90f35cde4bab47f84314645a56`), [component design](FEATURE_DECOMPOSITION.md) (`6700b432147e37e14bf0c4ee0c6dc8b56c48e908`), and the [released SQL contract](../../SPEC.md) (`4e1601079e762c4ea287c016d73e22927ffee73e`).

| Boundary | Evidence |
| --- | --- |
| SQL and startup | Traced the accepted three arities, exact macro and environment names, unset and empty values, and the default and manual paths. Checked the current generated dispatcher returns the first failing initializer code. The actual open-time failure behavior is a product test. |
| State and ownership | Compared the lifecycle rows against the brief. Validated the separate handling of absent and replaced attachments, pre-detach collision detection, independent blank values, reset, and preservation of the first error. Stock SQLite 3.46.1 preserved a view comment, distinguished an independent replacement, and left the attachment in place after rollback removed its view. |
| Consumers | Read the released [surface tests](../../../../infoschema/tests/test_surface.py) and [catalog tests](../../../../infoschema/tests/test_catalog.py). They already exercise the unqualified eponymous source from attached views, preserve SQL values and run with both trust settings. The new acceptance requires denial of stored calls to the scalar function and separate checks for the new entries in reflection inventories. |

The proposed autocommit boundary covers mutations only. Default automatic activation consumes an attachment slot, and metadata inventories may change because they reflect live state. Product tests will verify the initialization matrix and failure recovery on the custom build. No unresolved specification findings.
