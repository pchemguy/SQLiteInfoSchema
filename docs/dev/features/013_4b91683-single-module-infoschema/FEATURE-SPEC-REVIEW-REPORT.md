# Catalog feature specification review

**Ready.** The catalog contract covers the approved source argument defaults, source-specific reads, the catalog projection, and the companion view's migration. The existing specifications cover shortcut and activation behavior outside the explicit delta.

- Checked the query and declarations against the v0.11.0 catalog shortcut. The visible rowid, internal rows, NULLs, and native ordering are preserved.
- Checked source selection against named virtual table module arguments. Bare NULL selects the default, quoted names retain their meaning, and a missing source at scan time has a defined error outcome.
- Checked both trusted-schema settings, authorizer behavior, and activation recovery against the architecture and lifecycle. The addition to the live module inventory follows its current filter.
- Implementation verification remains necessary for module argument parsing, simultaneous scans, read-only startup, and creation and failure within caller savepoints. This review assessed the contract and source; no feature code was run.

[Specification](FEATURE-SPEC.md)
