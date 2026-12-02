# Revision plan: Native read-only activation

Campaign `005_1b3dda6` starts at `1b3dda67af9e0046ef9047fcec2ad13abaaa49d2` (v0.8.0) on `revision/005_1b3dda6-readonly-activation` and integrates into `main`. The maintainer authorized this focused repair. [GitHub issue #87](https://github.com/pchemguy/SQLiteInfoSchema/issues/87)

| Action | Outcome and owners | Verification |
| --- | --- | --- |
| V-001 | Repair the in-memory attachment in `src/infoschema.c` for direct `sqlite3_open_v2(..., SQLITE_OPEN_READONLY, ...)` calls. Keep the main handle read-only and preserve the manual and automatic policy choices. Cover the native connection in the existing pytest harness. | Reproduce the baseline failure, then run a native read-only open with default startup and with the runtime opt-out followed by `isa()`. Verify the view, read-only main, separate connection state, and both pytest roots. Exercise native MSVC and the GCC compile-omitted build. |

Target v0.8.1. Retain the report here and integrate the verified repair before publishing the patch release. The released Phase 8 archive records its original URI-based read-only test.
