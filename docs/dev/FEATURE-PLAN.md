# Phase 3 — Process environment

Phase 3 builds on the integrated reflection inventories. Its implementation branch is `feature/009_3f2b71b-environ`.

| Milestone | Outcome | Exit evidence |
| --- | --- | --- |
| 3.1 Environment inventory | Deliver the guarded module, public view and SQL tests together. | Observe the missing module with the switch enabled on the baseline. Rebuild and compare synthetic results through the module and view. Check the exact default and enabled inventories, activation and scan lifetime. |
| 3.2 Phase review | Verify the complete feature and incorporate the accepted contracts and user guidance. | Run pytest on both entry paths across undefined, zero and nonzero builds. Check the native client workflows, C layout and source release inputs. Record results and limits before integration. |

Milestone 3.2 depends on the verified inventory milestone. A host with automatic activation compiled out must still support explicit activation.
