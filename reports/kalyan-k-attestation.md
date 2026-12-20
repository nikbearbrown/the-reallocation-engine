# Verified-data attestation — health-tech PM sponsor triage (DRAFT)

## Executive summary

**What this is:** a draft sign-off sheet for a student project that helps an international student on a work visa find product-manager jobs at health-tech companies that have sponsored visas before. It lists every kind of value the project produces, where each value comes from, and where every number quoted in the project's documents was produced.

**Why read it:** a number with no traceable source is an output, not evidence. This sheet lets a reviewer check, line by line, that the project's claims rest on saved files rather than memory or guesses. It also holds the privacy and honesty checks the author must pass before publishing.

**What it found:**
- Every quoted number traces to a saved file: the company counts, the shortlist size, the keyword precision figures, the unit-test pass, the test-harness results and the break-test scores. The scans and the unit tests were re-run and saved on 2026-12-18.
- A few observations were never saved, and are labeled as such rather than presented as records: an error count seen in the author's terminal, and details read from two live job pages.
- One claim in the project's documents was **contradicted by its own data**, that every product-manager title in the sponsorship data is senior. It is now corrected: 6 of the 9 companies list a senior or director title, and 3 do not.
- Two earlier result files were produced before a scorer fix and would come out differently today.
- The privacy checks passed. The few scan matches were reviewed by hand and are public or placeholder text, not personal data or real keys.

The honesty checks and the signature are left for the author. This sheet is not attested until they are filled in.

## Technical header

- **Recipe:** `recipes/cases/2026fa/kalyan-karnati-healthtech-pm-sponsor-triage.md` v0.4.1 (DRAFT). Card: `…healthtech-pm-sponsor-triage.card.md`.
- **Drafted by:** Claude, 2026-12-17, from the files named below. Every "traced" verdict was checked against the named file in this session; checks marked *(counted 2026-12-17)* were re-counted directly from the data.
- **Updated:** Claude, 2026-12-18, from the 2026-12-18 evidence files (`reports/kalyan-k-scan-v1/v2/v3-2026-12-18.txt`, `reports/kalyan-k-unittest-2026-12-18.txt`, `reports/kalyan-k-ethics-gate-2026-12-18.txt`) and the findings fixed in recipe v0.4.1. Logged in `logs/runs/2026fa-kalyan-karnati-6.md`.
- **Status:** DRAFT. Not an attestation until the ethics gate is filled and the signature block is signed.
- **Label key:**

| Label | Meaning here |
|---|---|
| `record` | Read verbatim from a committed local dataset (80 Days CSV, BLS compact CSV). |
| `script-output` | Computed by a repo script and saved to a file. |
| `local-evidence` | In a local file, but hand-written or hand-derived (log, label fixture, config constant, expected value). |
| `external-source` | Read from outside the repo (a live web page) and not saved as a snapshot. Written in the project as "manual observation on <date>, page not saved". |
| `model-inference` | A guess by pattern or by a model (keyword lane, model-proposed labels, Claude's predictions). |
| `your-input` | A value a human chose (SOC code, fit, timeline, thresholds, decisions). |
| `missing` | No value: not supplied, not ingested, or not checked. |

## 1. Boundary table — every field this project emits

### 1a. `pm_title_scan.py` → `healthtech-pm-shortlist.csv`

| Field | Label | Note |
|---|---|---|
| `company_name` | record | 80 Days CSV |
| `industry_form_d` | record | Form D industry group |
| `lane` | script-output | `form-d-health` derived from a record; `keyword-health` is a regex guess (see `lane_source`) |
| `lane_source` | script-output | emits `record` or `model-inference` per row |
| `h1b_total_approvals`, `h1b_total_denials`, `approval_rate`, `median_salary_offered` | record | 80 Days CSV |
| `pm_evidence` | script-output | regex over `top_job_titles_sponsored`. `pm-title-listed` rests on a record; `not-in-top-titles` is an absence in a truncated list, **not** evidence of no PM sponsorship |
| `pm_titles_matched` | record | verbatim titles that matched the regex |
| `n_titles_listed` | script-output | count of the title list |
| `latest_form_d_date` | record | |
| `form_d_age_days` | script-output | run date − filing date |
| `funding_recency` | script-output | threshold `--max-funding-age-days 730` is your-input; `empty` = missing |
| `source_file` | script-output | path of the input file |
| `run_date` | your-input | CLI argument |
| stderr counts (scanned, per-lane in-lane / H-1B / PM, single-title rows) | script-output | saved in `run-2026-10-09/stderr.txt` (run 1); re-run and saved for v1/v2/v3 in `reports/kalyan-k-scan-v1/v2/v3-2026-12-18.txt` |

### 1b. `pm_title_scan.py` → `pm-soc-candidates.csv`

| Field | Label | Note |
|---|---|---|
| `onet_soc_code` | your-input | candidate list hard-coded as a human judgment (`PM_SOC_CANDIDATES`); O*NET has no PM occupation |
| `title`, `annual_median_wage`, `employment`, `job_zone`, `cognitive_pivot_score` | record | `data/bls/compact/soc_occupation_compact.csv` |
| `candidate_source` | your-input | emitted as `your-input (human SOC judgment)` |
| `values_source` | script-output | path of the BLS file |

### 1c. `eval_keyword.py` → `reports/kalyan-k-keyword-eval-2026-12-15.md`

| Field | Label | Note |
|---|---|---|
| `label` per company (fixture) | model-inference / your-input | 59 rows `model-inference, human-reviewed`; 5 rows `human-judgment` |
| `industry`, `website` per company | record | 80 Days CSV, first row per company |
| Matched, true positives, false positives, precision, labeled-health not matched | script-output | per version v1/v2/v3 |
| False-positive and missed-company lists | script-output | |
| Recall | missing | not measured: unmatched companies were never labeled |

### 1d. `break_keyword.py` → `reports/kalyan-k-honest-run-2026-12-17.txt`

| Field | Label | Note |
|---|---|---|
| Company names | local-evidence | fictional fixture `eval/fixtures/kalyan-k-keyword-break-cases.txt` |
| v1 / v3 classification (`health` / `not-health`) | script-output | the classification is itself a regex guess (model-inference about the company) |
| Matched text `[…]` | script-output | |
| "classified health" totals | script-output | |
| Intended truth per name | your-input | human reading of a fictional name, in `reports/kalyan-k-break-predictions.md` |

### 1e. `gate-harness.mjs` (G10/G11 and the run around them)

| Field | Label | Note |
|---|---|---|
| Fixture role values (p, factor, source) | your-input | synthetic test vectors, `scripts/score/fixtures/gate-cases.json` |
| Expected values (`expect`) | local-evidence | hand-derived; derivation in each `why` |
| Observed composite, vote_sum, gate_product, recommendation, reason | script-output | read from the scorer's emitted trace |
| G10 liveness source `missing`; G11 `your-input`; both Consider | script-output | `reports/kalyan-k-gate-harness-after-fix.txt` |
| PASS / FAIL / CAUGHT / MISSED tallies | script-output | harness counts |

### 1f. `role-scorer.mjs` trace fields, as used in runs 1, 2 and 5

| Field | Label | Note |
|---|---|---|
| `sponsorship.p` | your-input | the tier rule is the recipe's rule. **Run 1 `roles.json` labels it `record`**, a known mislabel corrected in run 2 |
| `sponsorship.tier` | your-input | recipe tier rule |
| `fit.p` | your-input | human/model judgment of fit; labeled `your-input` in runs 1–2 |
| `role_quality.p` | missing | not supplied in runs 1–2; weight is 0.0 anyway |
| `liveness.factor` — run 1 | missing | not supplied; the pre-fix scorer reported it as `1 [record]` |
| `liveness.factor` — run 2, Cohere / Hinge | external-source (scorer input labeled `record`) | manual observation on 2026-10-09, page not saved (`ats:liveness` blocked) |
| `liveness.factor` — run 2, Sirona / Nimble Rx | your-input | no posting identified |
| `liveness` — break run B1–B6 | your-input | synthetic |
| `timeline.factor` | your-input | |
| Weights and thresholds (0.35 / 0.30 / 0.0; 0.30 / 0.20 / 0.05) | local-evidence | `CONFIG` in `role-scorer.mjs`; `role_quality` weight and consider floor are marked `[VERIFY]` |
| `composite`, `vote_sum`, `contribution`, `gate_product`, `arithmetic` | script-output | |
| `recommendation`, `machine_recommendation`, `reason` | script-output | |
| `override` | your-input | none used |
| Final keep/skip decision (G6) | your-input | `worked-example.md` decision table |

## 2. Number trace table

"Traced" means the number appears in the named file, or follows by the stated arithmetic from numbers in it.

### 2a. Scan and data (run 1, 2026-10-09)

| Number | Reported in | Command | File | Label | Status |
|---|---|---|---|---|---|
| 30,369 companies scanned | recipe, logs 1/3 | `pm_title_scan.py --run-date 2026-10-09 --max-funding-age-days 730 --out-dir …/run-2026-10-09` | `run-2026-10-09/stderr.txt`; `reports/kalyan-k-scan-v1-2026-12-18.txt`; data row count *(counted 2026-12-17: 30,369)* | script-output | traced |
| 1,016 SOC rows | recipe, log 1 | direct row count | `data/bls/compact/soc_occupation_compact.csv` *(counted 2026-12-17: 1,016)* | record | traced (not in any saved script output) |
| form-d-health 4745 \| 288 \| 6 | logs 1/3 | same scan | `stderr.txt`; `reports/kalyan-k-scan-v1-2026-12-18.txt` | script-output | traced |
| keyword-health 1139 \| 64 \| 3 | logs 1/3 | same scan | `stderr.txt`; `reports/kalyan-k-scan-v1-2026-12-18.txt` | script-output | traced |
| 352 shortlist rows | recipe summary, log 1 | same scan | `stderr.txt`; `reports/kalyan-k-scan-v1-2026-12-18.txt`; `healthtech-pm-shortlist.csv` (352 rows) | script-output | traced |
| 64 sponsoring companies filed under technology or "Other" categories | recipe summary | same scan | `stderr.txt`; `reports/kalyan-k-scan-v1-2026-12-18.txt` (keyword-health with H-1B record) | script-output | traced |
| Cohere Health and Hinge Health among them | recipe summary (v0.4.1) | same scan | `output/kalyan-k-scan-v1/healthtech-pm-shortlist.csv`: both `keyword-health`, industry `Other Technology` *(checked 2026-12-18)* | record | traced |
| 9 companies with a PM title | recipe summary | same scan | `stderr.txt` (6 + 3); `reports/kalyan-k-scan-v1-2026-12-18.txt`; shortlist `pm_evidence` = 9 | script-output | traced |
| 6 of 9 list a Senior / Sr. / Director title; Nimble Rx, CipherHealth, Castle Biosciences do not | card #7, recipe summary (v0.4.1) | same scan | `output/kalyan-k-scan-v1/healthtech-pm-shortlist.csv` `pm_titles_matched` *(checked 2026-12-18)* | record | traced |
| 216 / 352 single-title lists | recipe, log 1 | same scan | `stderr.txt`; `reports/kalyan-k-scan-v1-2026-12-18.txt` | script-output | traced |
| 7 SOC candidate rows | log 1 | same scan | `pm-soc-candidates.csv` | script-output | traced |
| ≈ $70K wage spread across PM SOC codes | card #6 | arithmetic | `pm-soc-candidates.csv`: 171,200 (11-3021) − 101,190 (13-1111) = 70,010 | record | traced |
| Run 1 scorer: Apply 2 · Consider 2 · Skip 0 (0%) | log 1 | `role-scorer.mjs …/run-2026-10-09/roles.json` | `run-2026-10-09/role-scores.md` | script-output | traced (**pre-fix scorer**) |
| Run 2: Sirona/Nimble 0.446 Apply, Cohere 0.255 Consider, Hinge Skip; Apply 2 · Consider 1 · Skip 1 (25%) | log 1 | `role-scorer.mjs …/run-2026-10-09-live/roles.json` | `run-2026-10-09-live/role-scores.md` | script-output | traced (**pre-fix scorer; stale**, see Exceptions) |
| Skip rate 50% after human review | log 1 | human decision | `worked-example.md` line 155 | your-input | traced |

### 2b. Keyword evaluation (run 3, 2026-12-15)

| Number | Reported in | Command | File | Label | Status |
|---|---|---|---|---|---|
| 64 labeled; 50 health / 14 not-health | card, recipe, FRICTIONAL, log 3 | `eval_keyword.py --run-date 2026-12-15` | eval report; `eval/fixtures/kalyan-k-healthtech-keyword-labels.csv` *(counted 2026-12-17: 50 / 14)* | local-evidence | traced |
| 59 model-reviewed / 5 human-judgment labels | log 3 | same | eval report, run record | local-evidence | traced |
| v1 64 matched, 14 FP, precision 0.781 | card, recipe, FRICTIONAL | same | eval report | script-output | traced |
| v2 33 matched, 0 FP, precision 1.000; 17/50 missed | recipe, FRICTIONAL, log 3 | same | eval report | script-output | traced |
| v3 47 matched, 1 FP (Pivot Bio), precision 0.979 | card, recipe, FRICTIONAL | same | eval report | script-output | traced |
| v3 misses 4 of 50 (CareDox, MeetCaregivers, LevitasBio, Avail MedSystems) | card, recipe, FRICTIONAL | same | eval report | script-output | traced |
| v3 recovers 13 of the 17 v2 dropped | recipe | arithmetic | eval report: 17 − 4 | script-output | traced |
| "one relabel moves precision ≈ 0.02" | eval report | arithmetic | 1 / 47 ≈ 0.021 | script-output | traced |
| Pre-review: 52 / 12, v1 0.812, v2 dropped 19 / 52 | logs 1 (12/64 rejected) and 3 | `eval_keyword.py` before label review | `reports/kalyan-k-keyword-eval-2026-12-15-prereview.md` | script-output | traced |
| Akoya, Nimble Rx, CipherHealth kept under v3 | log 3, FRICTIONAL (v2 drops Akoya and Nimble Rx) | — | run-1 shortlist (all three keyword-health + PM); eval report (none in the v3 miss list; Akoya and Nimble Rx in the v2 miss list) | script-output | traced |
| 17 unit tests, all passing ("Ran 17 tests … OK") | recipe, log 3 | `python -m unittest discover …` | `reports/kalyan-k-unittest-2026-12-18.txt`; `test_pm_title_scan.py` has 17 `test_` methods *(counted 2026-12-17)* | script-output | traced |
| v2 scan keyword-health 502 \| 33 \| 1 | log 3 | `pm_title_scan.py --keyword-version v2` | `reports/kalyan-k-scan-v2-2026-12-18.txt` | script-output | traced |
| v3 scan keyword-health 716 \| 47 \| 3 | log 3 | `pm_title_scan.py --keyword-version v3` | `reports/kalyan-k-scan-v3-2026-12-18.txt` | script-output | traced |
| 0.979 measured on the 2026-12-15 snapshot | card #9, recipe | — | eval report date | script-output | traced |

### 2c. Scorer fix (run 4, 2026-12-16)

| Number | Reported in | Command | File | Label | Status |
|---|---|---|---|---|---|
| Original harness: 10 cases, all passing | FRICTIONAL, log 4 | `npm run score:gates` | `reports/kalyan-k-gate-harness-before-fix.txt` (the original 10 pass); `git show 3f6b813:scripts/score/fixtures/gate-cases.json` (10 cases) | script-output | traced |
| Before fix: 10 passed, 2 failed (G10, G11 → Apply) | FRICTIONAL, log 4 | `npm run score:gates` | `reports/kalyan-k-gate-harness-before-fix.txt` | script-output | traced |
| After fix: 12/12 baseline, 3/3 structural | FRICTIONAL, log 4, recipe | `npm run score:gates` | `reports/kalyan-k-gate-harness-after-fix.txt` | script-output | traced |
| Negative control: 2/2 mutants, 7 catches (5 gate-as-vote + 2 phantom-liveness) | FRICTIONAL, log 4 | same | after-fix file | script-output | traced |
| G10/G11 composite 0.555 → Consider | log 4 | same | after-fix file | script-output | traced |
| Scorer line refs: 83, 88, 89 (old); 91–93, 95 (now) | FRICTIONAL, logs 4, recipe history | — | old lines via `git show 3f6b813:scripts/score/role-scorer.mjs`; current file | local-evidence | traced |

### 2d. Honest run and break attempts (run 5, 2026-12-17)

| Number | Reported in | Command | File | Label | Status |
|---|---|---|---|---|---|
| B1 0.835 Apply | card #11, recipe, FRICTIONAL, log 5 | `npm run score -- eval/fixtures/kalyan-k-break-attempts.json …` | `reports/kalyan-k-honest-run-2026-12-17.txt` | script-output | traced |
| B2 −0.278 Skip (gated) | same | same | honest-run file (3 dp). The unrounded −0.2775 is in the predictions report (model arithmetic) and in `output/kalyan-k-break-run/role-scores.json` (gitignored) | script-output | traced |
| B3 0.555 Apply; B6 0.555 Apply | same | same | honest-run file | script-output | traced |
| B4 0.300 Apply | card #10, recipe, FRICTIONAL, log 5 | same | honest-run file | script-output | traced |
| B5 0.000 Skip (gated) | log 5 | same | honest-run file | script-output | traced |
| Apply 4 · Consider 0 · Skip 2 (33%) | log 5 | same | honest-run file (report table) | script-output | traced |
| 0.65 maximum composite | card #11, recipe, FRICTIONAL | arithmetic | `CONFIG`: 0.35 + 0.30 + 0.0 with every p ≤ 1 and gates ≤ 1 | local-evidence | traced |
| Keyword v1 9/11, v3 7/11 | log 5 | `python …/break_keyword.py` | honest-run file | script-output | traced |
| v3 fooled by 6 of 9 non-health names | card #3, recipe, FRICTIONAL | — | honest-run rows compared with the intended truth in `reports/kalyan-k-break-predictions.md` | script-output vs your-input | traced |
| 17/17 predictions matched | commit `b63931d` message, FRICTIONAL ("all predictions matched") | — | predictions report Comparison: 6/6 scorer + 11/11 keyword | model-inference vs script-output | traced |

### Untraced

None. Every number in the project's writing is traced above, or is an unsaved observation listed below with that label.

### Unsaved observations

These were seen by the author but never saved. They are labeled as observations, not records, and cannot be re-traced.

| Observation | Reported in | Label |
|---|---|---|
| `npm run verify` "6 out of sync errors" (session 1) | FRICTIONAL | seen in my terminal on 2026-12-15, not saved |
| Cohere Health PM posting: "3+ yrs PM", "posted pay from $101,000", "$110,00.00" typo, Greenhouse job 7532618003 | card #7 (3+ years only); log 1 and `roles.json` notes (both excluded from this PR) | manual observation on 2026-10-09, page not saved |
| Hinge Health Associate PM closed; "posted 2026-07-12" | recipe summary ("had closed"); log 1 and `roles.json` notes (both excluded from this PR) | manual observation on 2026-10-09, page not saved |

Resolved on 2026-12-18 (recipe v0.4.1):
- v2/v3 scan counts and the 17-test pass: now traced to the 2026-12-18 report files (§2b).
- "Live postings often require 3+ years" (card #7): rewritten to cite the one Cohere posting, labeled as an unsaved observation, "one posting, not a rate".
- "Several well-known digital-health employers" (recipe summary): replaced with two named companies traced to the shortlist (§2a).
- "README-to-be" figures: row removed; no README exists and no document quotes a README figure.

### Contradicted by the record — corrected in v0.4.1

| Claim | Reported in | What the file shows | Status |
|---|---|---|---|
| "Every PM title in the sponsorship data is senior" / "all of those titles are senior" | card #7, recipe executive summary (v0.4.0) | `healthtech-pm-shortlist.csv` `pm_titles_matched` includes **"Product Manager"** (Nimble Rx), **"Technical Product Manager"** (CipherHealth) and **"IT, Product Owner"** (Castle Biosciences), none marked senior. 6 of 9 companies list a Sr./Senior/Director title; these 3 list none. | **Corrected 2026-12-18:** card #7 and the recipe summary now state 6 of 9 and name the 3 companies. |

### Other exceptions found while tracing

- **Stale pre-fix result.** `run-2026-10-09-live/role-scores.md` scores Sirona and Nimble Rx as Apply (0.446) with `your-input` liveness. Under the current scorer (run 4 fix) both would be capped at Consider. The file is a true record of what the old scorer said; do not cite it as current behavior.
- **Liveness labeled `record` without a saved check.** Run 2 Cohere/Hinge liveness was a manual observation on 2026-10-09, page not saved. This is break case B3's limit occurring in a real run.
- **Superseded wording in FRICTIONAL session 2.** It says v3 "adds whole-word bio / rx / care" and "Whole-word matching misses …". That wording is **superseded by session 4** of the same file, which states that only med/medical and rx are whole-word. Read session 2 together with session 4.
- **Out of scope but noticed.** `modes/pm-opt-entry.md` (untracked) describes filtering 80 Days data "by PM SOC codes". The 80 Days audit (`SEC_DOL_H1b_data_mapped-audit.md`) says the CSV has **no SOC columns**. Review before that file is published.

### Excluded from this PR

These paths stay untracked and are not part of this pull request.

| Path | Why excluded |
|---|---|
| `modes/` | earlier mode assignment; contains the SOC-column claim noted above |
| `course/` (incl. `course/2026fa/submissions/kalyan-karnati/`) | run folders naming the real companies and postings the author targeted (personal job-search activity) |
| `logs/runs/2026fa-kalyan-karnati-1.md` | from the earlier mode assignment; records the author's personal job-search targets. Left untracked and unchanged |
| `.claude/settings.local.json` | local tool settings |
| `data/80-days-to-stay/data/SEC_DOL_H1b_data_mapped.csv`, `data/80-days-to-stay/data/SEC_data_flattend.csv` | large data files, never committed |

Rows above that say "log 1" or "`roles.json`" point to these excluded files. A reviewer of the PR alone will not see them.

## 3. Ethics gate

### 3a. Privacy (outputs pasted by the author)

Commands and captured output: `reports/kalyan-k-ethics-gate-2026-12-18.txt` (run by the author, 2026-12-18). The garbled `Γ£ô` characters in that file are the ✓ symbol shown wrongly by Windows PowerShell 5.1. This is a display quirk, not a failure.

| Check | Command | Expected | Pasted result | Pass? |
|---|---|---|---|---|
| Doctor privacy check | `npm run doctor` | "no private/PII paths are tracked" | `PRIVACY (no personal data committed)` / `✓ no private/PII paths are tracked` | ☑ |
| PII scan | `npm run pii-scan` | no findings in my files | `4 finding(s)`, all the email `i@izs.me`: `package-lock.json` (the public npm package author's address) and `TEST-REPORT.md` in other students' submission folders (`assignments/submissions/ethangomes14/`, `course/2026fa/submissions/ethangomes14/`, `course/2026fa/submissions/jayant-majji-14/`). These findings were already there and none are in my files. | ☑ (none in my files) |
| Secret scan, tracked files | `git grep -c … sk-ant / ANTHROPIC_API_KEY / api_key= / password=` | no real key values; each match reviewed | `archive/data-notes/All_A.md:2`. I reviewed both matches on 2026-12-18. Line 2362 is a placeholder (`GEMINI_API_KEY=YOUR_GEMINI_API_KEY`); line 2474 is code reading the key from `os.environ`. The file is a pre-existing upstream file. No real key values. | ☑ |
| Secret scan, untracked files about to be added | same with `--untracked` | as above | `archive/data-notes/All_A.md:2` (as above) and `reports/kalyan-k-attestation.md:1`. I reviewed the second match on 2026-12-18: it is this sheet's table row listing the search patterns. No real key values. | ☑ |
| Private paths not tracked | `git ls-files private data/ats` | only README / .gitignore / `*.example.*` | `data/ats/portals.example.yml`, `private/.gitkeep`, `private/README.md`, all scaffolding | ☑ |
| Personal files ignored | `git check-ignore -v search/resume.json private/ data/ats/ .env` | each path reported as ignored | Partial. `search/resume.json` ignored (.gitignore:50) and `.env` ignored (.gitignore:16). `private/` and `data/ats/` are NOT ignored on upstream main (pre-existing; manifest-check warning W2); they hold only scaffolding (`private/.gitkeep`, `private/README.md`, `data/ats/portals.example.yml`, see row above), and no personal file was ever placed there. Output appended to reports/kalyan-k-ethics-gate-2026-12-18.txt. | ⚠ partial, upstream gap |
| Working tree reviewed | `git status --short` | every untracked file deliberately kept or ignored | 12 untracked paths. The 6 excluded paths are listed under "Excluded from this PR" (§2). The rest are this PR's evidence: `reports/kalyan-k-attestation.md`, the ethics-gate file, the three scan files and the unittest file. | ☑ |

Decided by the author, 2026-12-18: `course/` (including `run-2026-10-09-live/`, which names the real companies and postings the author targeted) and `logs/runs/2026fa-kalyan-karnati-1.md` are excluded from this PR as personal job-search activity.

### 3b. Honesty

| Check | How to confirm | Pasted result / note | Pass? |
|---|---|---|---|
| Every model judgment is labeled | `lane_source = model-inference`; label fixture `label_source`; predictions report marked model judgment; `fit` labeled `your-input` | Confirmed 2026-12-18: keyword-lane rows carry `model-inference`; every label row has a `label_source` (model-inference human-reviewed, or human-judgment for the 5 I changed); the predictions report is marked as model judgment; fit and timeline are `your-input`. | ☑ |
| No invented metric | every number in section 2 is traced, or listed under Untraced / Contradicted | Every figure in section 2 cites a script and file; Untraced is empty; the remaining items are labeled as unsaved observations. | ☑ |
| Untraced numbers resolved | each row in Untraced is re-traced, relabeled as judgment, or removed | v2/v3 scan counts and the 17-test pass re-traced to the 2026-12-18 files; "6 out of sync errors" and the Cohere/Hinge details relabeled as unsaved observations; "often" and "well-known" removed. | ☑ |
| Contradicted claim corrected | card #7 and the recipe summary no longer say every PM title is senior | Corrected in recipe v0.4.1: 6 of 9 list a Senior or Director title; Nimble Rx, CipherHealth and Castle Biosciences do not. A search found no remaining "every PM title" or "all … senior". | ☑ |
| Known mislabels disclosed | run 1 `sponsorship.p` labeled `record`; run 2 liveness `record` from an unsaved manual check | Disclosed here, because log 1 is excluded from this PR: in run 1 I labeled `sponsorship.p` as `record`, but the p-values came from my own tier rule (`your-input`). In run 2, liveness for Cohere and Hinge was labeled `record` but came from a manual page check that was not saved. Both are break case B3 in practice. | ☑ |
| Recall gap stated | card and recipe say keyword recall is not measured | Card failure mode #3 and the recipe's limitations both state that recall is not measured and the true miss rate is unknown. | ☑ |

### Did not test

- Recall of any keyword version: health companies no pattern matched were never labeled.
- The v3 PM-title pattern against labels.
- `ats:liveness` end to end: it was blocked in runs 1–2, and liveness was checked manually.
- `bls:local-wage`: the inputs are not ingested.
- The scorer with a `--profile` that does not need sponsorship.
- Any real application outcome: the tool's advice is not validated against hiring results.

## Signature

Attested by: Kalyan Venkata Swamy Karnati  Date: 2026-12-18
