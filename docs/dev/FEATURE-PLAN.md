# Phase 8 — Information schema activation

Phase 8 delivers the [activation contract](FEATURE-SPEC.md) after completed Phase 7 and T-037. The release adds explicit SQL activation and creates the default information schema on future opens unless the caller or build opts out. Target v0.8.0. The release notes explain the startup change and both controls.

| Milestone | Outcome | Exit evidence |
| --- | --- | --- |
| 8.1 — Activate and configure the information schema | Applications can use `isa` to activate, reconfigure or reset their connection’s schema. A default custom build creates the first view on connection initialization. | Verify explicit activation, configuration and error handling with the shared C routine. Verify use at both trust settings, first registration of the native catalog, and the default, runtime-variable and compile-omitted build matrix. The final delivery task owns complete review and the milestone report. |
| 8.2 — Phase review | Verify the integrated custom SQLite build, current documentation, and release source package. | Close 8.1, review the combined change, run the full Linux GCC/Conda and Windows MSVC checks, verify the release artifacts, and integrate. Publish v0.8.0 from the verified default branch with notes describing the startup change and both opt-outs. |

Implement manual activation first so the same routine can be verified without startup effects. Then call it from the guarded initialization block and exercise new and existing consumers together. The demonstration uses two handles in one process. Open the first with the environment variable unset, set it before opening the second, and read the view on the first. Activate the second explicitly, change its alias or prefix, and reset it. This exercises process policy and connection-local ownership separately.

After final package review and verified preparation integration into `main`, obtain an eligible implementation branch and verify the Phase 8 GitHub label, both milestones, and all task issue associations before editing product files. The [build guide](../../tool/README.md#run-pytest-with-the-custom-library) supplies the custom Python and shell checks. Verify the default build on both platforms and the compile-omitted variant with the same tracked source and real preprocessor definition. Run both pytest roots and the supported layout without the root README. Record the source ID, mapped library and command for each exercised platform.

Update `VERSION` and `RELEASE-NOTES.md` together during the phase review. Rebuild `infoschema.c` and `infoschema.c.sha256` from the exact tracked source and verify the fixed names and checksum. After verified integration, publish the corresponding tag and GitHub release and read back the release and assets.
