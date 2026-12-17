# FRICTIONAL.md — PM Sponsor Check

## 2026-12-15 — session 1: branch and checks

### Summary
Branched `contrib/kalyan-k-pm-sponsor-check` from `upstream/main` to isolate contribution changes and ensure personal files (`search/resume.json`) remain excluded from the capstone repository.

### Verification & Troubleshooting
* **Privacy Check:** Passed `npm run doctor`.
* **Manifest Check:** `npm run verify` initially failed with 6 "out of sync" errors caused by Windows line endings (`core.autocrlf = true`). Resolved by setting `core.autocrlf = false` locally and re-checking out the files, after which `npm run verify` passed.
* **File Cleanup:** Caught and recovered a misplaced résumé file that had accidentally been saved as `Documents` during workspace cleanup.

## 2026-12-15 — session 2: keyword filter evaluation

### What I did
* Refactored `pm_title_scan.py` so the lane, keyword and PM-title logic can be tested, and added unit tests (standard library only, no network, no model calls).
* Built a 64-row labeled set of the companies the original keyword filter matched, and reviewed every label myself. I changed two: Pivot Bio (crop microbes, agriculture) and Probiotic Labs (consumer supplements) are not health companies.

### Results (from reports/kalyan-k-keyword-eval-2026-12-15.md)
* v1 (original): 64 matched, precision 0.781. Most false matches were "media" companies caught by "med".
* v2 (strict): precision 1.000, but it dropped health companies the tool exists to find, including Nimble Rx and Akoya, two of the three keyword-lane companies with a PM title.
* v3 (strict on "med", adds whole-word bio / rx / care): 47 matched, one false match (Pivot Bio), precision 0.979.

### Decision
Chose v3. Perfect precision in v2 cost the PM-evidence companies, which defeats the purpose. v3 removes the media noise and keeps them.

### What still isn't known
* Whole-word matching misses health words inside longer names: CareDox, MeetCaregivers, LevitasBio, Avail MedSystems (4 of 50 labeled health companies).
* Recall is not measured: health companies no pattern matched were never labeled.

### Card and recipe
Added "contract violation" (phantom liveness) and "drift" failure modes. The drift was real: the recipe cited `role-scorer.mjs` line 83, but the code had moved to line 88. Fixed in the same commit.