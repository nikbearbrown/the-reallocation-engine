---
status: DRAFT
todos_open: 2
last_gate: null
attestation: null
recipe_version: 0.4.1
---

# healthtech-pm-sponsor-triage — PM roles at health-tech companies

## Executive summary

**What this is:** an operating recipe for an international master's student on F-1 OPT who is looking for **product manager** jobs at **health-tech companies** and needs an employer that will sponsor an H-1B.

**Why read it:** the engine's usual sponsorship check answers "does this company sponsor anyone?" A PM needs "does this company sponsor *product managers*?", and the public record answers that badly. Product management has no occupation code of its own, sponsorship titles are stored as a short "top titles" list, and many health-tech companies register their funding under a technology category instead of a health one. Each gap quietly removes good employers or promotes weak ones.

**What it found on its first run:** of 352 health-related companies with sponsorship records, only 9 list a product-management title; 6 of those 9 list a Senior or Director title, and Nimble Rx, CipherHealth and Castle Biosciences do not. A filter on the official health industry categories would have dropped 64 sponsoring companies filed under technology or "Other" categories, including Cohere Health and Hinge Health. The one entry-level PM posting found at a shortlisted company had closed (manual observation on 2026-10-09, page not saved). The scorer reported "posting checked" for postings nobody checked, and ranked unchecked roles above checked ones. The recipe adds gates for each.

Two customers: this file is for the agent; `recipes/cases/2026fa/kalyan-karnati-healthtech-pm-sponsor-triage.card.md` is for the human.

**Handoff condition (done when):** the shortlist CSV has one row per company with an H-1B record in either lane, every row carries `lane_source` and `pm_evidence` labels, stderr prints per-lane counts (`in-lane | with H-1B record | PM title listed`), every role sent to the scorer has an **explicit** `liveness` object, and every decision whose liveness was not checked is marked `TENTATIVE`. "Looks right" is not the condition.

## When to use it

- The student's target is a PM, product owner, or technical PM role.
- The target industry is health care software, digital health, health data, or clinical tools.
- The student needs H-1B sponsorship after OPT, so sponsorship is a binding constraint (profile `authorization` does not match the scorer's no-sponsorship pattern).

Do **not** use it for engineering or data-science roles; those titles dominate the sponsored-title lists, and the generic sponsorship check works better for them.

## Required reads

1. `SNICKERDOODLE.md` — gates, provenance, labels.
2. `DOMAIN.md` — runnable command surface and known gaps.
3. `book/chapters/07-who-sponsors-the-80-days-sponsorship-scorer.md` — especially "verify role type matches filing history" and Unknown ≠ Avoid.
4. `book/chapters/09-is-the-role-any-good-bls-onet-role-quality.md` — SOC codes and role quality.
5. `book/chapters/11-the-bayesian-role-scorer.md` — composite and gates.
6. `data/80-days-to-stay/data/SEC_DOL_H1b_data_mapped-audit.md` — confirms **no SOC columns** in the 80 Days CSV.

## Data and scripts

### Existing (in the repo today)

| What | Path / command | Status |
|---|---|---|
| Company × funding × sponsorship table | `data/80-days-to-stay/80-days-csv/mapped_student_employment_targets_v3.csv` (30,369 rows; fields used: `industry`, `Total Approvals`, `Total Denials`, `Approval_Rate`, `median_salary_offered`, `top_job_titles_sponsored`, `latest_funding_date`) | committed, local |
| SOC role-quality table | `data/bls/compact/soc_occupation_compact.csv` (1,016 rows; fields used: `onet_soc_code`, `title`, `annual_median_wage`, `employment`, `job_zone`, `cognitive_pivot_score`) | committed, local |
| Posting liveness | `npm run ats:liveness -- <job-url>` (`scripts/ats/check-liveness.mjs`) | needs `npm install` (Playwright) and network |
| Metro wage | `npm run bls:local-wage -- --metro "<BLS area title>" --soc <SOC>` | needs repo `.venv` and `data/bls/local-wage/*` inputs (not present in a fresh clone — see Stop conditions) |
| Composite scorer | `npm run score -- <roles.json> --out-dir <dir> --md <report.md>` (`scripts/score/role-scorer.mjs`) | runs offline |

### Proposed (do not exist as maintained scripts)

| Proposal | Why it belongs | Status |
|---|---|---|
| **`pm_title_scan.py`** — two-lane health-tech filter + PM-title detection + SOC candidate table | No existing script answers "does this company sponsor PMs?" or catches health-tech companies filed under a technology category. | **prototype** at `scripts/contrib/2026fa/kalyan-karnati-pm-title-sponsor-scan/pm_title_scan.py`; runs 1 and 3 (see run logs); importable functions, `--keyword-version v1\|v2\|v3`, 17 unit tests, keyword precision eval (`eval_keyword.py`); not adopted |
| **Raw DOL LCA title lookup** — query every LCA filing for a company by `JOB_TITLE`, with `SOC_CODE` | `top_job_titles_sponsored` is a truncated list (216 of 352 shortlist rows list exactly one title). Only the full DOL disclosure file can confirm or refute PM sponsorship. | **not built; data not in repo**. [TODO: DATA] ingest DOL LCA disclosure file via an ingest script under `scripts/fetch/` |
| **PM title → SOC crosswalk** | O*NET has no "Product Manager" occupation; employers file PMs under several codes. A shared, reviewed table would replace each student's guess. | **not built**. [TODO: DEFINE] crosswalk built from LCA `JOB_TITLE`→`SOC_CODE` counts once the raw file exists |

## Phase gates

Each company/role stops at the first failed gate.

| Gate | Test | Pass | Fail |
|---|---|---|---|
| G0 profile | Student supplies: target metros, OPT end date, sponsorship need. Timeline factor is set by the student. | continue | stop — no timeline factor is invented |
| G1 lane | `industry` is a Form D health group (`Other Health Care`, `Biotechnology`, `Pharmaceuticals`, `Hospitals and Physicians`, `Health Insurance`) → `form-d-health` (`record`). Else if `industry` ∈ {`Other Technology`, `Computers`, `Other`} and name/website matches the v3 health keyword pattern (Workflow step 3) → `keyword-health` (`model-inference`). | `form-d-health` continues; `keyword-health` waits for **human confirmation** that the company is health-tech | out of scope |
| G2 sponsorship record | `Total Approvals` > 0 | shortlist row | not on shortlist; the company is **Unknown, never Avoid** |
| G3 PM evidence | A title in `top_job_titles_sponsored` matches `product (manager\|owner\|management\|lead)`; under v3 also `head of product` and `associate product` | `pm-title-listed` | `not-in-top-titles` — a truncated list, **not** evidence the company never sponsored a PM |
| G4 liveness | `npm run ats:liveness -- <url>` ran on the actual posting **on the company's own job board** (fallback when the script cannot run: open the company board page and record what it shows, with the date); result written as an explicit `liveness` object | factor from the check, source `record` | decision is **TENTATIVE and can never be Apply**; the `liveness` field is still written explicitly (see Stop conditions) |
| G4b experience | Posting's required years of PM experience compared with the profile's | fit set from the comparison (`your-input`) | a role requiring more years than the profile has gets fit ≤ 0.3; it is not silently kept at a default |
| G5 role quality | Human chooses the SOC code from the candidate table | record SOC + wage + pivot score with source | if no SOC is chosen, role quality stays empty; nothing is defaulted |
| G6 decision | Named human reads the report and keeps or skips each role | logged | no decision is final until logged |

### Sponsorship tier rule (proposed, labeled `your-input`)

| Tier | Rule | `sponsorship.p` |
|---|---|---|
| Proven | `Total Approvals` ≥ 10, `Approval_Rate` ≥ 90, `pm-title-listed` | 0.9 |
| Likely | `Total Approvals` ≥ 10, `Approval_Rate` ≥ 90, `not-in-top-titles` | 0.6 |
| Unknown | anything else with a record | 0.3 [VERIFY] |

The counts are `record`; the tier and p-value are this recipe's rule, so `sponsorship.source` = `your-input`.

## Workflow

1. Confirm inputs exist:
```bash
test -f data/80-days-to-stay/80-days-csv/mapped_student_employment_targets_v3.csv && test -f data/bls/compact/soc_occupation_compact.csv
```
2. Run the scan (prototype, offline):
```bash
python3 scripts/contrib/2026fa/kalyan-karnati-pm-title-sponsor-scan/pm_title_scan.py --run-date YYYY-MM-DD --max-funding-age-days 730 --keyword-version v3 --out-dir course/2026fa/submissions/kalyan-karnati/run-YYYY-MM-DD
```
   Always pass `--keyword-version v3`. The CLI default is v1 (run-1 behavior), kept only for backward compatibility.
3. **Stop.** Human reviews every `keyword-health` row and rejects false matches with evidence (website domain, sponsored titles). This review is still required under v3, which has known false matches: Pivot Bio in the labels, and 6 of 9 fictional non-health names in the break cases (`reports/kalyan-k-break-predictions.md`).

   **Keyword pattern (DEFINE, closed 2026-12-15 — v3):**
   - Health keyword: `\bmed(ical)?\b|health|clinic|patient|thera|pharm|\bbio|\brx\b|care\b`
   - PM title: `product\s+(manager|owner|management|lead)|head\s+of\s+product|associate\s+product`
   - Reasoning: v3 anchors only some terms. `med(ical)` and `rx` must be whole words, `bio` must start a word, `care` must end one, and `health`, `clinic`, `patient`, `thera` and `pharm` stay unanchored substrings. Those anchors remove v1's "media" / "-rx" / "-med" / "Career" false matches, and keeping `bio`, `rx` and `care` recovers 13 of the 17 labeled health companies the stricter v2 dropped.

   Precision on the 64 keyword-health companies with an H-1B record that v1 matched in run 1. Labels were reviewed by Kalyan Karnati on 2026-12-15: 50 health, 14 not-health. Sources: `reports/kalyan-k-keyword-eval-2026-12-15.md`, `logs/runs/2026fa-kalyan-karnati-3.md`.

   | Version | Matched | True positives | False positives | Precision | Labeled-health not matched |
   |---|---|---|---|---|---|
   | v1 | 64 | 50 | 14 | 0.781 | 0/50 |
   | v2 | 33 | 33 | 0 | 1.000 | 17/50 |
   | v3 | 47 | 46 | 1 (PIVOT BIO) | 0.979 | 4/50 |

   Limitations:
   - This measures precision only. Recall is **not** measured: health companies no pattern matched were never labeled.
   - v3 still misses keywords hidden inside longer words (CAREDOX, MEETCAREGIVERS, LEVITASBIO, AVAIL MEDSYSTEMS).
   - v3 false positives on prefix/suffix/substring matches and on whole health words in non-health names (Biograph, Daycare, Therapod, Pharmhouse; Medical Media, Health Club), and a miss with no keyword (CardioSync). These are fictional break cases in `reports/kalyan-k-break-predictions.md` (card failure mode #3).
   - The v3 PM-title pattern is not evaluated against labels.

   Re-check after any pattern or label change:
```bash
python -m unittest discover -s scripts/contrib/2026fa/kalyan-karnati-pm-title-sponsor-scan -v
python scripts/contrib/2026fa/kalyan-karnati-pm-title-sponsor-scan/eval_keyword.py --run-date YYYY-MM-DD
```
4. Human reads `pm-soc-candidates.csv` and records a chosen SOC per role.
5. For each kept company, find the PM posting on the company's own board (not an aggregator copy) and run `npm run ats:liveness -- <job-url>`. Record the posting's required years of experience and posted pay.
6. Build `roles.json` with **explicit** `liveness` and `timeline` objects, then:
```bash
npm run score -- <run-dir>/roles.json --out-dir <run-dir> --md <run-dir>/role-scores.md
```
7. Human writes the keep/skip decision per role. Log the run in `logs/runs/2026fa-kalyan-karnati-<n>.md`.

## Output contract

**Shortlist CSV** `healthtech-pm-shortlist.csv`, one row per company with an H-1B record in either lane:

```
company_name, industry_form_d, lane [form-d-health | keyword-health], lane_source [record | model-inference],
h1b_total_approvals, h1b_total_denials, approval_rate, median_salary_offered,
pm_evidence [pm-title-listed | not-in-top-titles], pm_titles_matched, n_titles_listed,
latest_form_d_date, form_d_age_days, funding_recency [recent | stale | empty],
source_file, run_date
```

**SOC candidate CSV** `pm-soc-candidates.csv`: `onet_soc_code, title, annual_median_wage, employment, job_zone, cognitive_pivot_score, candidate_source = your-input, values_source`.

**Human report** `role-scores.md` (scorer output), plus a decision table:

| Company | Lane | Tier | PM evidence | Liveness checked? | SOC chosen | Decision | Decided by / date |
|---|---|---|---|---|---|---|---|

## What this recipe can and cannot verify

**Can verify (record):** the company has H-1B approvals in the 80 Days data; the counts, approval rate, and median offered salary; whether a PM title appears in its top sponsored titles; its Form D industry group and latest filing date; the national wage and cognitive-pivot score of a chosen SOC code.

**Cannot verify:**
- Whether a company **never** sponsored a PM. The title list is truncated, and there are no SOC codes in the 80 Days data.
- Whether a `keyword-health` company is actually health-tech. A keyword match is inference. Keyword precision is measured on 64 labeled companies; recall is not.
- Which SOC code an employer will file a PM role under. That is a human judgment until a crosswalk exists.
- Whether the company sponsors **now**, for **this** team. The record is retrospective (Ch. 7).
- Whether the posting is live, unless `ats:liveness` actually ran.
- What this employer pays. OEWS and LCA medians are not offers.

## Stop conditions

- **Always write an explicit `liveness` object in `roles.json`.** Since 2026-12-16, `role-scorer.mjs` labels a missing liveness factor `missing` (not `record`) and caps a role whose liveness is `missing` or `your-input` at Consider, with the reason "liveness not checked". This is verified by gate-harness cases G10/G11 and the `phantom-liveness` negative-control mutant (`reports/kalyan-k-gate-harness-after-fix.txt`). The guard checks only the source label: a `liveness` object that says `record` is trusted whether or not a check ran. So write `record` only when `ats:liveness` (or the dated board-page fallback) actually ran. If it did not run, write `{"factor": 1, "source": "your-input"}` and mark the decision TENTATIVE (card failure mode #5, Phantom liveness).
- A role whose liveness was not checked is never reported as Apply, whatever its composite (enforced by the scorer for `missing` / `your-input` liveness).
- **Zero or missing sponsorship evidence is never Apply when the profile needs sponsorship.** The scorer does not enforce this: with sponsorship p = 0 it returned Apply at exactly 0.300 (break case B4, card failure mode #10). Always write `sponsorship.tier`, because a role without a tier skips the soft-tier demotion. A role with sponsorship p ≤ 0.05 is recorded as Skip by the human, whatever the scorer says. A scorer-side sponsorship gate is proposed, not built.
- **Every `p` and `factor` in `roles.json` is between 0 and 1 before scoring.** The scorer does not validate ranges: p = 1.7 was scored (composite 0.835, above the 0.65 maximum), and liveness −0.5 printed a negative composite (break cases B1/B2, card failure mode #11). An out-of-range value stops the run until it is corrected at its source. Scorer-side validation is proposed, not built.
- `keyword-health` rows enter the scorer only after a human confirms each one.
- `not-in-top-titles` is never converted to an "Avoid" or 0 sponsorship.
- `bls:local-wage` prints `missing .venv` or its `data/bls/local-wage/` inputs are absent → record `missing: inputs-not-ingested`; do not substitute the national median.
- Do not pick a SOC code for the student; present the candidate table.
- Skip rate below 50% → flag "check the inputs", as the scorer does; do not tune the tier rule mid-run to raise it.
- **Drift.** The v3 keyword precision (0.979) and the 64 reviewed labels belong to the 80 Days snapshot used on 2026-12-15. After any refresh of the 80 Days data, stop before scoring: re-run the unit tests and `eval_keyword.py`, and update this recipe and the card in the same commit. Until that re-check is done, report keyword precision as unmeasured for the new snapshot (card failure mode #9).

## Logging template — `logs/runs/2026fa-kalyan-karnati-<n>.md`

Students do not edit `logs/RUN_LOG.md` (CONTRIBUTING.md); entries go in per-student run files using the `_shared.md` format:

```markdown
## YYYY-MM-DD — healthtech-pm-sponsor-triage run <n>

- **Recipe:** recipes/cases/2026fa/kalyan-karnati-healthtech-pm-sponsor-triage.md (v<recipe_version>, DRAFT)
- **Inputs:** 80 Days CSV (rows scanned), soc_occupation_compact.csv, roles.json (n roles), run date
- **Commands:** exact commands run, in order
- **Outputs:** shortlist CSV, SOC candidate CSV, role-scores.md/json (paths)
- **Result:** per-lane counts (in-lane | H-1B record | PM listed); keyword rows confirmed/rejected; decisions (Apply/Consider/Skip, skip rate)
- **Gates:** which gates ran; who cleared each, when; liveness checked yes/no per role
- **Open issues:** blockers (network, .venv, missing data), defects found, label corrections
```
