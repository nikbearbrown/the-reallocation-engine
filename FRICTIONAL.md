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


## 2026-12-16 — session 3: scorer liveness fix

### What I found
The existing gate harness had 10 cases, all passing, but every case supplied liveness explicitly. None tested a role with no liveness field, so the scorer's default (factor 1, labeled "record") was never exercised. The harness's own notes admitted it could not catch a fake liveness label.

### What I did
* Approved editing the shared core file `scripts/score/role-scorer.mjs`.
* Added two test cases: G10 (no liveness field) and G11 (liveness from `your-input`).
* Before the fix: both came out **Apply** with the reason "gates healthy" (FAIL, reports/kalyan-k-gate-harness-before-fix.txt).
* Fix: a missing liveness is labeled `missing`, and missing or `your-input` liveness is capped at Consider.
* After the fix: 12/12 pass, G1–G9 unchanged, and both negative-control mutants are caught, so reverting the fix makes the harness fail (reports/kalyan-k-gate-harness-after-fix.txt).

### What still isn't covered
* A liveness entry that claims `record` without a real check behind it is still trusted. The guard checks the label, not the check.
* Timeline has the same default pattern (role-scorer.mjs, now line 95). Left out of scope.

### Drift, again"
The fix made my recipe and card describe a bug that no longer existed. Updated both to v0.3.0 in the same session, which is the Drift failure mode I added yesterday.


## 2026-12-17 — session 4: honest run and break attempts

### What I did
* Built six synthetic break cases for the scorer (B1–B6) and eleven fictional company names to try to fool the v3 keyword filter. Predictions were written down before I ran anything (reports/kalyan-k-break-predictions.md).
* Ran everything myself in PowerShell; raw output is in reports/kalyan-k-honest-run-2026-12-17.txt, not hand-edited.

### What broke
* B1: an impossible input (sponsorship p = 1.7) was scored, not rejected, giving 0.835, above the 0.65 maximum.
* B2: a negative liveness printed a negative composite (-0.278), while the reason text says a closed gate zeroes the composite.
* B3: a fake "record" liveness label scores exactly like a checked one.
* B4, the most serious: zero sponsorship chance still came out Apply (0.300), for a profile that requires sponsorship.
* Keyword: v3 still matched 6 of 9 fictional non-health names (Biograph, Daycare, Therapod, Pharmhouse, Medical Media, Health Club) and missed CardioSync.

### What it taught me
All predictions matched, but the run exposed an error in my own card: it said v3 "matches whole words only," which was false. Only med/medical and rx are whole-word; bio and care are anchored on one side, and the rest match anywhere. It took a deliberate break attempt to catch my own overclaim. Corrected the card and recipe (v0.4.0) and added failure modes #10 (zero sponsorship can be Apply) and #11 (unvalidated inputs).

### Not fixed, on purpose
The sponsorship gate and input range checks are proposed, not built. Each should get a failing harness case first, the same way I fixed liveness.

### Small quirk
One summary line in the run file shows garbled symbols because Windows PowerShell 5.1 mangled ✓ → ·. The numbers are intact.

## 2026-12-18 — session 5: attestation and ethics gate

### What the attestation found
Tracing every number back to a file exposed problems in my own documents:
* My card and recipe said "every PM title in the sponsorship data is senior." The data says otherwise: 6 of 9 list a Senior or Director title; Nimble Rx, CipherHealth and Castle Biosciences do not. Corrected (recipe v0.4.1).
* Several numbers had no saved file behind them: the v2/v3 scan counts and the 17-test pass. I re-ran both and saved the output in reports/.
* Job-page details for Cohere and Hinge were labeled `record`, but I only viewed the pages and never saved them. Relabeled as "manual observation, page not saved."
* "6 out of sync errors" from session 1 can't be re-created because I fixed the cause; labeled as seen in my terminal, not saved.

### Ethics gate (reports/kalyan-k-ethics-gate-2026-12-18.txt)
* doctor: no private paths tracked. pii-scan: 4 findings, all a public npm author email in package-lock.json and other students' files, none in mine.
* Secret scan: the only matches were a placeholder and code reading an environment variable in a pre-existing upstream file, plus my own attestation listing the search patterns. I checked each line myself. No real keys.
* search/resume.json and .env are ignored. private/ and data/ats/ are not ignored on upstream main, a pre-existing gap; they only hold scaffolding. Marked partial rather than ticking it.

### Decisions
Excluded course/, modes/, log 1, my local Claude settings and the large data CSVs from this PR. Log 1 and course/ record which real companies I was targeting, which is personal job-search activity. Signed the attestation after reading it.

## 2026-12-18 — session 6: README, fork cleanup, audit attempt

### README and clean-clone test
Wrote the contribution README (scripts/contrib/.../README.md): what it is, how to run it, how I validated it, why I made my decisions. Tested the commands in a fresh clone of my fork: 17 unit tests passed and the gate harness passed 12/12 with both mutants caught. The test also showed Windows needs `git clone -c core.longpaths=true`, now in the README. My disk was full during the test (0 bytes free); freed space by deleting old installers.

### Removed my personal files from my fork's public main
My Setup Exercise required search/resume.json, profile.yml and gaps.md in my fork's main branch. Once that assignment was graded, I reset main to upstream and force-pushed, so those files are no longer in my fork's branches or history. Kept a local-only backup branch.

### Frictional audit does not run on Windows
The instructor's audit tool crashed on Windows (os.O_DIRECTORY doesn't exist there). A local patch let it write its report, but the same Linux-only flags block it from reading folders, so most checks came back "Blocked," including commit history and this file. Only 5 artifact checks ran. I did not patch the checks themselves, since that would change the audit's findings. Report kept at Downloads/frictional-report-1 (not committed). The audit needs WSL, macOS or Linux for a real result.



## 2026-12-20 — session 7: portfolio and video

### Claude Code access ended
Claude Code refused to run with "403: Your role does not include access to this feature," and re-login showed "Claude Code access has not been granted for this account." Northeastern's Claude chat still worked, so I drafted the portfolio case study in Claude chat from my signed attestation and saved it myself with Notepad.

### Portfolio
Added PORTFOLIO.md for hiring managers: the problem, what I built, one honest headline metric (the scorer no longer recommends unchecked postings: G10/G11 failed before the fix, 12/12 pass after, guarded by a mutant), keyword precision 0.781 -> 0.979 with recall not measured, verified vs. inferred, failure modes including B4, and how I caught my own overclaims.

### Video
Recorded with PowerPoint's screen recorder. The live, uncut segment runs the 17 unit tests, the gate harness (12/12 PASS, both mutants caught), and shows the saved before-fix output (G10 and G11 FAIL). Practiced the commands first so nothing failed unexpectedly. My disk had dropped to 0.6 GB free, so I deleted the old Brutalist toolkit (1.3 GB) and temp files before recording.