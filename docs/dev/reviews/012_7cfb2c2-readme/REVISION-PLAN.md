# README revision for environment access and SQLite binary paths

Campaign `012_7cfb2c2` starts at [main, 7cfb2c2d498113a5e61351403ca864370c6de2f2](https://github.com/pchemguy/SQLiteInfoSchema/commit/7cfb2c2d498113a5e61351403ca864370c6de2f2) on `revision/012_7cfb2c2-readme` and returns to `main`. The maintainer accepted R01–R10 from the README review, preserving the existing composition. This is a documentation revision. The [behavior contract](../../SPEC.md), released source, tests, external harnesses and version stay unchanged.

## A-001 — Explain optional capabilities from discovery to maintenance

Revise the [README](../../../../README.md) as a single coordinated edit, then record the checks in REVISION-REPORT.md.

- R01, R06–R08 — Probe both registrations, describe loader results beside stats, flag process access early and show how to identify a desktop client's engine.
- R02 — Show which interfaces are usable before activation, while attached and after detachment. Identify all helpers that require companion views.
- R04–R05 — Compare local and external build defaults and document the GCC smoke query compatibility issue. Repairing that hook belongs in the harness repository.
- R03, R09 — Explain the full suite's startup assumption, how to check a manual-only build and how to require a positive path check. Adapting pytest to manual-only builds remains separate.
- R10 — Extend the source guide with native cursor and scalar examples, ownership, trust and verification.

Verify the examples on Linux with loadable and bundled builds, enabled and disabled. Check the older release, a suppressed startup, manual-only activation, custom names, detachment, unavailable paths, view columns and internal links. Compare the build guidance with both harnesses. Review the final diff, publish the action with its evidence and integrate into main.
