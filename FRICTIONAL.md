# FRICTIONAL.md — PM Sponsor Check

## 2026-12-15
## Summary
Branched `contrib/kalyan-k-pm-sponsor-check` from `upstream/main` to isolate contribution changes and ensure personal files (`search/resume.json`) remain excluded from the capstone repository.

## Verification & Troubleshooting
* **Privacy Check:** Passed `npm run doctor`.
* **Manifest Check:** `npm run verify` initially failed with 6 "out of sync" errors caused by Windows line endings (`core.autocrlf = true`). Resolved by setting `core.autocrlf = false` locally and re-checking out the files, after which `npm run verify` passed.
* **File Cleanup:** Caught and recovered a misplaced résumé file that had accidentally been saved as `Documents` during workspace cleanup.
