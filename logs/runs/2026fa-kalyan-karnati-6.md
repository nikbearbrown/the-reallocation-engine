## 2026-12-18 — healthtech-pm-sponsor-triage run 6 (attestation findings fixed)

### Executive summary

This entry records the fixes made after the draft sign-off sheet was checked against the project's own data. One claim, that every product-manager title in the sponsorship data is senior, was false. It is corrected to what the data shows: 6 of 9 companies list a senior or director title and 3 do not. Details read from two live job pages that were never saved are now labeled as unsaved observations, not records. Counts that earlier had no saved output now point to files saved today. The privacy section of the sign-off sheet is filled from today's checks, which passed. The honesty checks and the signature are still open for the author. Nothing was committed.

### Run record

- **Recipe:** recipes/cases/2026fa/kalyan-karnati-healthtech-pm-sponsor-triage.md (v0.4.0 → v0.4.1, DRAFT; `todos_open` 2 unchanged).
- **Purpose:** fix the findings in reports/kalyan-k-attestation.md. No code changed; no scorer or scan logic touched.
- **Inputs (evidence files produced by Kalyan Karnati in their own terminal, Windows PowerShell 5.1, 2026-12-18):**
  - reports/kalyan-k-scan-v1-2026-12-18.txt, reports/kalyan-k-scan-v2-2026-12-18.txt, reports/kalyan-k-scan-v3-2026-12-18.txt: `pm_title_scan.py --keyword-version v1|v2|v3` stderr counts. v1 reproduces run 1 (30,369 scanned; form-d-health 4745 | 288 | 6; keyword-health 1139 | 64 | 3; 352 rows; 216/352 single-title). v2 gives keyword-health 502 | 33 | 1 and v3 gives 716 | 47 | 3, matching log 3.
  - reports/kalyan-k-unittest-2026-12-18.txt: "Ran 17 tests … OK".
  - reports/kalyan-k-ethics-gate-2026-12-18.txt: doctor, pii-scan, secret scan (tracked and untracked), tracked private paths, git status.
  - output/kalyan-k-scan-v1/healthtech-pm-shortlist.csv (gitignored), read to check PM titles: 6 of 9 PM-title companies list a Senior/Sr./Director title (Thermo Fisher, Teladoc, Akoya, Sirona, Juno, Modern Clinics). Nimble Rx ("Product Manager"), CipherHealth ("Technical Product Manager") and Castle Biosciences ("IT, Product Owner") do not. Cohere Health and Hinge Health are both `keyword-health`, industry `Other Technology`.
  - Secret-scan matches re-checked by `git grep -n`: archive/data-notes/All_A.md:2362 (`GEMINI_API_KEY=YOUR_GEMINI_API_KEY`, a placeholder) and :2474 (code reading `os.environ`).
- **Artifact changes (approved by Kalyan Karnati after reviewing the plan, 2026-12-18):**
  - Card failure mode #7: "every PM title is senior" replaced with 6 of 9 plus the three company names. The Cohere 3+ years point is kept as one posting, labeled "manual observation on 2026-10-09, page not saved", "one posting, not a rate".
  - Recipe v0.4.1 executive summary:
    - the senior claim is corrected the same way;
    - "filed under technology" becomes "filed under technology or 'Other' categories", because the keyword lane includes the `Other` and `Computers` groups;
    - "several well-known digital-health employers" (a judgment with no count) is replaced with Cohere Health and Hinge Health, traced to the shortlist;
    - the Hinge "had closed" sentence is labeled "manual observation on 2026-10-09, page not saved".
  - reports/kalyan-k-attestation.md:
    - executive summary and header updated;
    - the scan counts cite the 2026-12-18 scan files, and the unit-test pass cites the unittest file;
    - new traced rows for 6 of 9 senior and for Cohere/Hinge;
    - Untraced is now empty, with a new "Unsaved observations" table: "6 out of sync errors" seen in my terminal on 2026-12-15, not saved; the Cohere and Hinge details are manual observations on 2026-10-09, page not saved;
    - the contradicted claim is marked corrected;
    - the FRICTIONAL session-2 "whole-word" wording is noted as superseded by session 4;
    - new "Excluded from this PR" list;
    - ethics gate §3a filled from the 2026-12-18 file.
- **Excluded from this PR (left untracked, unchanged):** modes/; course/; logs/runs/2026fa-kalyan-karnati-1.md (earlier mode assignment; personal job-search targets); .claude/settings.local.json; data/80-days-to-stay/data/SEC_DOL_H1b_data_mapped.csv and SEC_data_flattend.csv.
- **Not changed, by decision:** FRICTIONAL.md (the superseded wording is noted in the attestation only); the label fixture's Cohere/Hinge rows (80 Days record data, not job-page details).
- **Open issues:**
  - `git check-ignore -v …` was not captured in the 2026-12-18 ethics-gate file, so that row stays unchecked.
  - Attestation §3b honesty checks and the signature are left for the author.
  - The Cohere and Hinge details can never be re-traced; the pages were not saved.
  - Nothing committed.
