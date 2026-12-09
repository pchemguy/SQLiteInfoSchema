# Review plan for source comments

Review src/infoschema.c at main commit 42f189e as one translation unit. Trace the inventory declarations through the cursor callbacks first, then trace naming, activation, rollback and both entry points. Check the comments against actual control flow and the activation, inventory and SQL surface tests. Include empty scans, interrupted scans, custom names, repeated activation, failed attachment and caller savepoints. Publish the findings before changing the source.
