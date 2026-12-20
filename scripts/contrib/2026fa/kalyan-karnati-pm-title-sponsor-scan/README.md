# PM Sponsor Check

## Executive summary

**What this is:** a guide to a student contribution that helps an international student find product-manager jobs at health-tech companies with a public record of sponsoring work visas. It explains how to run the tool and why its output can be trusted.

**Why read it:** a tool that ranks jobs for visa-dependent students is only useful if its numbers can be checked. This guide shows each check, the command that repeats it, and the saved file that holds its result. Every step runs offline except one optional web check, and none needs an AI model or an API key.

**What it found:**
- The improved health-company word filter is right 0.979 of the time on 64 companies that a person reviewed by hand. How many health companies it misses is unknown.
- A scoring bug that treated unchecked job postings as checked is fixed. Tests prove the fix: they failed before it and pass after it.
- Deliberate attempts to break the tool found four problems that are documented but not yet fixed. The most serious is that a role with zero chance of visa sponsorship can still be recommended.

## Why do you believe its output?

### 1. What it is

PM Sponsor Check is a contribution to the Reallocation Engine for F-1 students targeting product-manager roles at health-tech companies that have sponsored H-1B workers. It has three parts:
- a **tested keyword and PM-title scan** (`pm_title_scan.py`, with unit tests and a precision eval);
- a **liveness fix in the shared role scorer** (`scripts/score/role-scorer.mjs`), pinned by gate-harness cases G10 and G11;
- a **recipe and card pair**: the agent recipe and the human card.

### 2. How to run it

These steps start from a fresh clone of `github.com/kalyan-northeastern/the-reallocation-engine`, on branch `contrib/kalyan-k-pm-sponsor-check`. You need Node and Python 3 (tested with Node v20 and Python 3.12). The Python scripts use only the standard library.

- **Internet:** only the clone, `npm install` and the optional `npm run ats:liveness -- <job-url>` posting check need a connection. Everything below runs offline.
- **No model and no API key** is needed for any step.
- **Python command:** use `python3` on Linux/macOS. On Windows, replace `python3` with `python`.
- **Windows clone:** some upstream files under `assignments/` have very long paths. Clone with `git clone -c core.longpaths=true …` into a short folder, or the checkout fails with "Filename too long".
- **`npm install`:** the unit tests, the gate harness and the scorer use only Node and Python built-ins and run without it. Install it for the rest of the repository's scripts, such as `ats:liveness`, which uses Playwright.

```bash
git clone https://github.com/kalyan-northeastern/the-reallocation-engine.git
cd the-reallocation-engine
git checkout contrib/kalyan-k-pm-sponsor-check
npm install

# 1. Unit tests for the keyword, lane and PM-title logic (17 tests)
python3 -m unittest discover -s scripts/contrib/2026fa/kalyan-karnati-pm-title-sponsor-scan -v

# 2. Scorer gate harness, including G10/G11 and both negative-control mutants
npm run score:gates

# 3. Keyword precision of v1/v2/v3 against the 64 reviewed labels
#    (--report keeps the output out of reports/ so the committed eval is not touched)
python3 scripts/contrib/2026fa/kalyan-karnati-pm-title-sponsor-scan/eval_keyword.py --run-date 2026-12-15 --report output/kalyan-k-keyword-eval.md

# 4. The scan with the recommended v3 pattern (always pass --keyword-version v3; the CLI default is v1)
python3 scripts/contrib/2026fa/kalyan-karnati-pm-title-sponsor-scan/pm_title_scan.py --run-date 2026-12-18 --max-funding-age-days 730 --keyword-version v3 --out-dir output/kalyan-k-scan-v3

# 5. The break attempts: six bad scorer inputs, then eleven fictional company names
npm run score -- eval/fixtures/kalyan-k-break-attempts.json --out-dir output/kalyan-k-break-run --md output/kalyan-k-break-run/role-scores.md
python3 scripts/contrib/2026fa/kalyan-karnati-pm-title-sponsor-scan/break_keyword.py
```

Windows (PowerShell), the same Python steps:

```powershell
python -m unittest discover -s scripts/contrib/2026fa/kalyan-karnati-pm-title-sponsor-scan -v
python scripts/contrib/2026fa/kalyan-karnati-pm-title-sponsor-scan/eval_keyword.py --run-date 2026-12-15 --report output/kalyan-k-keyword-eval.md
python scripts/contrib/2026fa/kalyan-karnati-pm-title-sponsor-scan/pm_title_scan.py --run-date 2026-12-18 --max-funding-age-days 730 --keyword-version v3 --out-dir output/kalyan-k-scan-v3
python scripts/contrib/2026fa/kalyan-karnati-pm-title-sponsor-scan/break_keyword.py
```

`output/` is gitignored, so none of these commands change tracked files. The full workflow, including the human review gates, is in the recipe (`recipes/cases/2026fa/kalyan-karnati-healthtech-pm-sponsor-triage.md`).

### 3. How I validated it

Every number below appears in the trace table of `reports/kalyan-k-attestation.md`, next to the command and file that produced it.

**(a) Keyword precision against 64 human-reviewed labels.** The labels cover every keyword-lane company with an H-1B record that the original pattern matched: 50 health and 14 not-health, all reviewed by me.

| Version | Matched | False positives | Precision | Labeled-health not matched |
|---|---|---|---|---|
| v1 (original) | 64 | 14 | 0.781 | 0/50 |
| v2 (strict) | 33 | 0 | 1.000 | 17/50 |
| v3 (recommended) | 47 | 1 (Pivot Bio) | 0.979 | 4/50 |

Recall is **not measured**: health companies that no pattern matched were never labeled.
- Reproduce: step 3 above.
- Report: `reports/kalyan-k-keyword-eval-2026-12-15.md`.
- The 17 unit tests pass: step 1, saved in `reports/kalyan-k-unittest-2026-12-18.txt`.
- Scan counts per version: step 4, saved in `reports/kalyan-k-scan-v1-2026-12-18.txt`, `reports/kalyan-k-scan-v2-2026-12-18.txt` and `reports/kalyan-k-scan-v3-2026-12-18.txt`.

**(b) Gate harness: the liveness fix.** The original harness had 10 passing cases, and none of them omitted liveness.
- I added G10 (no liveness field) and G11 (liveness from `your-input`).
- **Before the fix:** 10 passed and 2 failed. G10 and G11 both came out Apply.
- **After the fix:** 12/12 baseline cases and 3/3 structural checks pass. G10 and G11 score 0.555 and are capped at Consider. The negative control catches both mutants (2/2, 7 catches). Reverting the fix makes the harness fail.
- Reproduce: step 2.
- Reports: `reports/kalyan-k-gate-harness-before-fix.txt` and `reports/kalyan-k-gate-harness-after-fix.txt`.

**(c) Break attempts, predictions written first.** I wrote predictions for six scorer break cases (B1–B6) and eleven fictional company names before running anything. All 17 matched: 6/6 scorer cases and 11/11 keyword rows. The scorer run gave Apply 4 · Consider 0 · Skip 2 (33%). The keyword filter classified 9/11 names as health under v1 and 7/11 under v3.
- Reproduce: step 5.
- Predictions: `reports/kalyan-k-break-predictions.md`.
- Raw output, not hand-edited: `reports/kalyan-k-honest-run-2026-12-17.txt`.

**(d) What broke and is not fixed.** All of these are reproduced by step 5 and recorded in `reports/kalyan-k-honest-run-2026-12-17.txt`.

| Case | What happened | Why it matters |
|---|---|---|
| B1 | An impossible sponsorship probability of 1.7 was scored, not rejected: 0.835 Apply | above the 0.65 maximum any valid input can reach; the scorer does not range-check inputs |
| B2 | A negative liveness factor printed a composite of −0.278 (Skip) | the decision is right but the number is invalid, and the reason text says the gate "zeroes the composite" |
| B3 | A fake `record` liveness label scored 0.555 Apply, the same as the B6 control | the guard checks the label, not whether a check ran |
| B4 | Zero sponsorship chance still scored 0.300, exactly the Apply threshold | the most serious finding for an F-1 student whose profile requires sponsorship |
| Keyword v3 | Fooled by 6 of 9 fictional non-health names (Biograph, Daycare, Therapod, Pharmhouse, Medical Media, Health Club); missed CardioSync | v3 anchors only some terms, so a person must review every keyword row |

The recipe's stop conditions cover these cases until code fixes exist. The person, not the scorer, records zero-sponsorship roles as Skip, and every `p` and `factor` must be between 0 and 1 before scoring.

### 4. Why I made the decisions I made

- **v3 over v2.** v2 reached precision 1.000 but dropped 17 of the 50 labeled health companies, including Nimble Rx and Akoya. Those are two of the three keyword-lane companies with a PM title, which defeats the tool's purpose. v3 gives up one false positive and keeps them.
- **Branching from upstream main.** I made the branch from upstream `main`, not from my working fork, so my résumé and other personal files could never ride along into a public pull request.
- **Labeling missing liveness instead of hiding it.** The old scorer printed liveness `1 [record]` for a check that never ran, which is a number with no record behind it. The fix keeps the arithmetic and labels the value `missing`, and an unchecked role is never Apply. A reader can see the gap instead of trusting a fake value.
- **Reporting B1 and B4 rather than fixing them before the deadline.** The liveness fix earned trust because a failing harness case came first. A rushed sponsorship gate or range check without that failing case would be an unproven change to a shared file. Both are documented as proposed, not built, and guarded by recipe stop conditions in the meantime.
- **Excluding `course/`, `modes/` and log 1.** The run folders under `course/` and the first run log name the real companies and postings I was targeting. That is personal job-search activity, so it stays out of a public repository. `modes/` belongs to an earlier assignment, and one of its notes contradicts the data.

The dated record of each decision, including what went wrong, is in `FRICTIONAL.md`.

## What it cannot know

From the attestation's "Did not test" list:

- The recall of any keyword version: health companies no pattern matched were never labeled.
- How the v3 PM-title pattern performs against labels.
- Whether `ats:liveness` works end to end: it was blocked in the early runs, and liveness was checked by hand.
- Metro-adjusted wages (`bls:local-wage`): its inputs are not ingested.
- How the scorer behaves with a profile that does not need sponsorship.
- Any real application outcome: the tool's advice is not validated against hiring results.

## File map

Everything this branch adds or changes relative to upstream `main`:

| Path | What it is |
|---|---|
| `scripts/contrib/2026fa/kalyan-karnati-pm-title-sponsor-scan/README.md` | this file |
| `…/pm_title_scan.py` | two-lane health-tech filter, PM-title detection, SOC candidate table; `--keyword-version v1\|v2\|v3` |
| `…/test_pm_title_scan.py` | 17 unit tests (standard library, offline) |
| `…/eval_keyword.py` | keyword precision against the reviewed labels |
| `…/break_keyword.py` | prints the v1/v3 classification and matched text for the fictional break names |
| `scripts/score/role-scorer.mjs` | *changed:* missing liveness labeled `missing`; missing or `your-input` liveness capped at Consider |
| `scripts/score/gate-harness.mjs` | *changed:* new expectation keys and a second negative-control mutant (`phantom-liveness`) |
| `scripts/score/fixtures/gate-cases.json` | *changed:* adds G10 and G11 |
| `recipes/cases/2026fa/kalyan-karnati-healthtech-pm-sponsor-triage.md` | the agent recipe (v0.4.1, DRAFT) |
| `recipes/cases/2026fa/kalyan-karnati-healthtech-pm-sponsor-triage.card.md` | the human card, 11 named failure modes |
| `eval/fixtures/kalyan-k-healthtech-keyword-labels.csv` | the 64 reviewed labels |
| `eval/fixtures/kalyan-k-break-attempts.json` | six synthetic scorer break cases (B1–B6) |
| `eval/fixtures/kalyan-k-keyword-break-cases.txt` | eleven fictional company names |
| `reports/kalyan-k-keyword-eval-2026-12-15.md`, `…-prereview.md` | keyword eval after and before the label review |
| `reports/kalyan-k-gate-harness-before-fix.txt`, `…-after-fix.txt` | harness output before and after the liveness fix |
| `reports/kalyan-k-break-predictions.md` | predictions written before the break run, with results compared |
| `reports/kalyan-k-honest-run-2026-12-17.txt` | raw output of the break run |
| `reports/kalyan-k-scan-v1-2026-12-18.txt`, `…-v2-…`, `…-v3-…` | saved scan counts per keyword version |
| `reports/kalyan-k-unittest-2026-12-18.txt` | saved unit-test output |
| `reports/kalyan-k-ethics-gate-2026-12-18.txt` | privacy and secret-scan output |
| `reports/kalyan-k-attestation.md` | the signed verified-data attestation: boundary table, number trace, ethics gate |
| `logs/runs/2026fa-kalyan-karnati-3.md` … `-6.md` | run logs: keyword eval, scorer fix, honest run, attestation fixes |
| `FRICTIONAL.md` | dated record of decisions and friction |

Not in this branch, on purpose: `course/`, `modes/`, `logs/runs/2026fa-kalyan-karnati-1.md`, `.claude/settings.local.json` and the large `data/80-days-to-stay/data/*.csv` files.
