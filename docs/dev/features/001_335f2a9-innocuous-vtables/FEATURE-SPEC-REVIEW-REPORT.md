# Stored-schema specification review

**Ready.** Reviewed [FS-1 through FS-5](FEATURE-SPEC.md) against the [feature brief](FEATURE.md), [component review](FEATURE_DECOMPOSITION.md), public query oracles and the existing cursor and native allocation tests.

The constructor has one defined success/error boundary. View creation and consumption are distinct in FS-2. A reopened connection and a fired trigger exercise execution. FS-3 covers an attached view with a local public-name reference. FS-4 makes the trusted-schema setting, data access, and lifetime of the attachment the caller's responsibility. FS-5 retains the SQL parser and its controlled-input regression. The released GCC results in the [architecture assessment](FEATURE_ARCHITECTURE.md) establish the failing strict-mode baseline. No new SQL name, schema migration or build switch is required.
