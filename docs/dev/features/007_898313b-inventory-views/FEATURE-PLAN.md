# Phase 9 — Information schema inventories

| Milestone | Outcome | Exit evidence |
| --- | --- | --- |
| 9.1 — Inventory views and matching virtual tables | Six activated views and the public virtual tables with the `is__` prefix. | Compare live results with the [SQL contract](FEATURE-SPEC.md), verify migration, view-prefix normalization and both trust settings, and run activation and recovery checks. |
| 9.2 — Phase review | Verified integrated build and release with a migration note. | Run the rebuilt custom SQLite suites and shell examples, review public documentation, and verify source assets and their checksum. |

After the preparation package passes review and integrates into `main`, verify the Phase 9 label, milestone and task issue associations before work begins. First update the vtab names and their direct consumers, then install the view set in the activator and exercise both paths. Phase review reconciles the accepted contract, tests and release notes.

Verify with the project's custom GCC/Conda build and native Windows MSVC where available. Use the actual loaded engine and test both pytest roots. Exercise default, runtime-omitted and compile-omitted activation. Record what was exercised and any platform limits.

The candidate release is v0.9.0, consistent with the project's pre-1.0 phase versioning. The release notes identify all eleven replacements and the `is__` view-prefix rule. Publish after verification and integration into the default branch. The release contains `infoschema.c` and `infoschema.c.sha256` from the exact release commit.

## Repository layout

| Area | Owner |
| --- | --- |
| Inventory registration and companion creation | `src/infoschema.c` |
| Activation, failure and savepoint checks | `infoschema/tests/test_activation.py` |
| Direct and stored SQL consumers | Existing inventory, function, surface and runtime tests, including mapped-library checks |
| Public SQL and migration | `README.md`, current specification and shortcut reference |
| Release | `VERSION`, `RELEASE-NOTES.md`, and the campaign's verification records |
