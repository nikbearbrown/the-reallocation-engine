## 2026-12-15 — healthtech-pm-sponsor-triage run 3 (keyword-pattern precision eval)

- **Recipe:** recipes/cases/2026fa/kalyan-karnati-healthtech-pm-sponsor-triage.md (v0.1.0, DRAFT) — workflow step 3, `[TODO: DEFINE]` keyword regex
- **Inputs:** 80 Days CSV (30,369 rows scanned); eval/fixtures/kalyan-k-healthtech-keyword-labels.csv (64 rows = every keyword-health company with an H-1B record under v1, from run 1); run date 2026-12-15
- **Commands:**
  1. `python scripts/contrib/2026fa/kalyan-karnati-pm-title-sponsor-scan/pm_title_scan.py --run-date 2026-10-09 --max-funding-age-days 730 --out-dir <scratch>` before and after the refactor; shortlist and SOC CSVs byte-identical, stderr counts identical (default and `--keyword-version v1`)
  2. same command with `--keyword-version v2` and `--keyword-version v3` (scratch output, not kept)
  3. `python -m unittest discover -s scripts/contrib/2026fa/kalyan-karnati-pm-title-sponsor-scan -v`
  4. `python scripts/contrib/2026fa/kalyan-karnati-pm-title-sponsor-scan/eval_keyword.py --run-date 2026-12-15`
  5. `node scripts/conformance.mjs scripts/contrib/2026fa/kalyan-karnati-pm-title-sponsor-scan eval/fixtures/kalyan-k-healthtech-keyword-labels.csv reports/kalyan-k-keyword-eval-2026-12-15.md`
- **Outputs:** reports/kalyan-k-keyword-eval-2026-12-15.md (post-review); reports/kalyan-k-keyword-eval-2026-12-15-prereview.md (same eval on model-only labels, kept for the record); label fixture; eval_keyword.py; test_pm_title_scan.py; pm_title_scan.py refactored (importable functions, `--keyword-version v1|v2|v3`, default v1)
- **Result:**
  - Unit tests: 17 run, 17 OK.
  - Labels: 50 health, 14 not-health.
  - Keyword precision on the 64 labeled rows (TP / matched):
    - v1: 50/64 = 0.781
    - v2: 33/33 = 1.000, but 17/50 labeled-health rows not matched
    - v3: 46/47 = 0.979; the one false positive is PIVOT BIO; 4/50 labeled-health rows not matched (AVAIL MEDSYSTEMS, CAREDOX, LEVITASBIO, MEETCAREGIVERS)
  - Pre-review run (model labels only, 52 health / 12 not-health): v1 0.812, v2 1.000 (19/52 not matched).
  - Scan keyword-health lane (in-lane | H-1B record | PM title listed):
    - v1: 1139 | 64 | 3
    - v2: 502 | 33 | 1
    - v3: 716 | 47 | 3 (Akoya, Nimble Rx, CipherHealth all kept)
  - form-d-health lane is unchanged across versions: 4745 | 288 | 6.
- **Gates:**
  - G1 keyword label review: all 64 rows reviewed by Kalyan Karnati, 2026-12-15.
    - 5 rows are `human-judgment`: PIVOT BIO and PROBIOTIC LABS relabeled to not-health; GINKGO "borderline", MERIDIAN BIOTECH "low evidence" and SMITH HEALTH "name-only evidence" kept as health.
    - The other 59 are `model-inference, human-reviewed`.
  - Choice of v3 as the default: not made; the scan default stays v1 until the recipe is updated.
  - G4–G6 not run this session.
- **Open issues:**
  - Recall is not measured: companies no pattern matched are unlabeled. Proposed next step: hand-label a sample of v1-unmatched Other Technology / Computers / Other companies.
  - v3's PM-title pattern = v2's; neither is evaluated against labels.
  - The recipe/card `[TODO: DEFINE]` is not yet closed (edits under recipes/ need plan mode).
  - On Windows, the shortlist `source_file` uses backslashes (pre-existing; not changed, to keep v1 output identical).
  - Nothing committed.
- **TODO closure (2026-12-15):** recipe `[TODO: DEFINE]` keyword regex closed → v3 recommended (value, reasoning, v1/v2/v3 precision table and recall limitation in Workflow step 3); scan command now passes `--keyword-version v3`, CLI default stays v1. Recipe v0.1.0 → v0.2.0, `todos_open` 3 → 2 (open: `[TODO: DATA]` LCA ingest, `[TODO: DEFINE]` PM→SOC crosswalk), status DRAFT. Card updated in the same change: "Keyword noise" failure mode now carries the measured result; new failure mode "Keywords hidden inside longer words" (CareDox, MeetCaregivers, LevitasBio, Avail MedSystems); scan command updated; eval command added. Approved by Kalyan Karnati (plan reviewed before editing).
