# Inventory specification review

Reviewed the [SQL contract](FEATURE-SPEC.md) against the six requested projections, approved names and current activation contract. The contract specifies columns, SQLite values, order keys, ties, the first-equals split, saved names and reset, failure ownership, and rollback behavior. The shell rejected all six raw PRAGMA sources in stored views at `trusted_schema=OFF` and returned rows through the existing innocuous table sources.

A second probe found that a view named `is_funcs` selecting the same name is circular. Qualifying it with `main` is invalid in an attached stored view. The revised contract preserves case-insensitive `is_` prefixes through a distinct internal source registration and requires a regression check. The specification is ready for package review.

## Prefix amendment recheck

The initial alternate registration proposal above is superseded. Compared the seven view base names with all twelve module names, including the unprefixed catalog. Every possible generated-name match required the exact prefix `is__` under case-insensitive comparison. The normalized prefix eliminates all six matches. The revised contract covers casing, preserving unrelated prefixes, effective-prefix no-ops, migration of all eleven names, and a distinct unprefixed catalog. Implementation and runtime verification remain pending.
