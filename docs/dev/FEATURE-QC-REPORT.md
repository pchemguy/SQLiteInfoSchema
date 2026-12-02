# Inventory views package review

**Ready for implementation authorization.** Reviewed the preparation sources at `51d017bd890ca4850ab5c43aba98d6fad7b7ffa1` against the accepted Phase 8 contract and the maintainer's scope amendment. The current `main` tip `6bb8f53280d15cde2ae5e8b4d3f77db2b6f1aef0` adds an independent exploration-note edit. The documentation merge preserves it.

| Check | Result |
| --- | --- |
| SQL surface and migration | The brief and specification agree on six view names, matching sources, columns and ordering. The eleven-name migration covers every prefixed vtab. The existing `main_sqlite_schema` name is retained. |
| Prefix behavior | Name comparison across the seven view basenames and twelve registered names found six matches, all requiring `is__`. Removing the final underscore from a case-insensitive exact match removes those collisions. The spec covers saving the effective prefix and using it on a repeated call or reactivation. |
| Activation and data contract | The scope preserves the attachment ownership, trust and savepoint contract. Verification covers both trust settings, option splitting, failure and retry, custom prefixes, and the startup opt-outs. |
| Task and file ownership | Phase 9 stages registration and consumer migration in T-041, view activation and regression in T-042, and review and release in T-043. Each deliverable has one owner and a verification boundary. |
| Tracking | Verified all nine campaign associations under milestone 26. FDOCS-001–008 were closed and FDOCS-009 was open at review entry. |
| Baseline runtime | The existing v0.8.2 Linux custom build passed all 101 pytest cases. The new behavior is specified for implementation. |

Product implementation requires authorization and verified Phase 9 tracking. No release is part of this preparation merge.
