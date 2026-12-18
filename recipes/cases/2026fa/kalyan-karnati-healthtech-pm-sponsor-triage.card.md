# healthtech-pm-sponsor-triage — human card

**Audience:** an international master's student on OPT deciding which health-tech PM roles are worth an application, and the advisor reviewing that list.
**Agent twin:** `recipes/cases/2026fa/kalyan-karnati-healthtech-pm-sponsor-triage.md`
**Chapters:** 7 (sponsorship), 9 (role quality), 11 (scorer).

## Purpose

Answer: *which health-tech companies have a public record of sponsoring H-1B workers, and which of those show evidence of sponsoring product managers specifically?* When the record cannot answer, the card says so instead of guessing.

## What it can verify

- A company has H-1B approvals in the 80 Days data, with counts and approval rate.
- A product-management title appears in that company's *top* sponsored titles.
- The company's Form D industry group and latest filing date.
- National median wage and cognitive-pivot score for a SOC code **you** choose.

## What it cannot verify

- That a company never sponsored a PM. The title list is short and there are no occupation codes in this data.
- That a company found by keyword is really a health company. How often the keyword is right was measured on 64 labeled companies; how many health companies it misses was not.
- Which occupation code the employer will file your role under.
- Whether they sponsor now, for this team, or whether the posting is still open (unless the liveness check ran).
- What this employer will pay you.

## Annotated commands

Scan (offline; writes the shortlist and the SOC candidate table). Always pass `--keyword-version v3`, the measured pattern; without it the scan uses the original v1 pattern. Use a new run folder so earlier runs are not overwritten:

```bash
python3 scripts/contrib/2026fa/kalyan-karnati-pm-title-sponsor-scan/pm_title_scan.py --run-date YYYY-MM-DD --max-funding-age-days 730 --keyword-version v3 --out-dir course/2026fa/submissions/kalyan-karnati/run-YYYY-MM-DD
```

Check the keyword patterns (offline; unit tests, then precision of v1/v2/v3 against the reviewed labels; writes a report under `reports/`):

```bash
python -m unittest discover -s scripts/contrib/2026fa/kalyan-karnati-pm-title-sponsor-scan -v
python scripts/contrib/2026fa/kalyan-karnati-pm-title-sponsor-scan/eval_keyword.py --run-date YYYY-MM-DD
```

Liveness for each kept posting (needs `npm install` and internet):

```bash
npm run ats:liveness -- <job-url>
```

Score (always include an explicit `liveness` object per role):

```bash
npm run score -- course/2026fa/submissions/kalyan-karnati/run-2026-10-09/roles.json --out-dir course/2026fa/submissions/kalyan-karnati/run-2026-10-09 --md course/2026fa/submissions/kalyan-karnati/run-2026-10-09/role-scores.md
```

## What it produces

- A shortlist where every company is labeled by how it got there (`record` health category vs. `model-inference` keyword) and by PM evidence (`pm-title-listed` vs. `not-in-top-titles`).
- A SOC candidate table showing how much the wage changes depending on the code you pick.
- A scored report; decisions are TENTATIVE until liveness has run.

## Named failure modes

1. **Category miss.** Health-tech software companies often register under "Other Technology." A health-only filter drops them silently. Mitigation: the keyword lane, labeled as inference.
2. **Keyword noise.** "med" matches "media". The original pattern (v1) matched 64 sponsoring companies, and on the labels reviewed 2026-12-15, 14 were not health companies (precision 0.781). The recommended pattern (v3) matched 47 with one false match: Pivot Bio, a crop-microbe company (precision 0.979). Source: `reports/kalyan-k-keyword-eval-2026-12-15.md`. Mitigation: run with `--keyword-version v3`; a person still reviews every keyword row before scoring.
3. **Partial word boundaries.** v3 is not a whole-word pattern. Only `med`/`medical` and `rx` must stand as whole words. `bio` must start a word, `care` must end one, and `health`, `clinic`, `patient`, `thera` and `pharm` match anywhere, even inside a longer word. That mix removes v1's "media" and "Career" matches but leaves two errors.
   - **False matches** on fictional test names: Biograph Films, Daycare Robotics, Therapod Gaming and Pharmhouse Records (keyword at the start or end of a word), and Medical Media Partners and Health Club Fitness (a real health word in a non-health name). That is 6 of the 9 non-health test names.
   - **Misses** where the anchor blocks the keyword: CareDox, MeetCaregivers, LevitasBio and Avail MedSystems, 4 of 50 labeled health companies, plus CardioSync Monitoring, a health name with no keyword at all.

   Sources: `reports/kalyan-k-keyword-eval-2026-12-15.md`, `reports/kalyan-k-break-predictions.md`. Health companies outside the 64 labeled ones are not counted, so the true miss rate is unknown. Mitigation: a person reviews every keyword row; a future hand-labeled sample of companies no pattern matched.
4. **Truncated-title demotion.** A large sponsor whose PM filings are not in its short title list looks weaker than a small company that happens to list one PM. Mitigation: `not-in-top-titles` is never Avoid; the raw LCA lookup is the real fix.
5. **Phantom liveness (contract violation).** The scorer used to treat a missing liveness field as "checked": it printed liveness `1 [record]` for a check that never ran, which is a number with no record behind it, a verified-data contract violation. **Fixed in code 2026-12-16:** a missing field is now labeled `missing`, and missing or `your-input` liveness is capped at Consider. This is guarded by two harness cases (G10, G11) and a negative-control mutant that fails if the fix is reverted. Remaining limit: a liveness object that claims `record` without a real check behind it is still trusted. Mitigation: always write liveness explicitly, and use `record` only when the check actually ran.
6. **SOC choice drives wage.** The same PM job can map to codes whose national medians differ by about $70K. Mitigation: the student chooses and records the code; nothing is defaulted.
7. **Seniority mismatch.** Of the 9 companies with a PM title in the sponsorship data, 6 list a Senior or Director title; Nimble Rx, CipherHealth and Castle Biosciences do not. One live posting I checked, Cohere Health's PM role, asked for 3+ years of PM experience (manual observation on 2026-10-09, page not saved). That is one posting, not a rate. An early-career PM can score well on sponsorship and still be unqualified. Mitigation: the experience gate.
8. **Stale aggregator copies.** Job aggregators kept copies of removed roles. Mitigation: check only the company's own board.
9. **Drift.** The v3 precision (0.979) was measured on the 80 Days data snapshot used on 2026-12-15. When that data is refreshed, the keyword precision and the 64-row labels can go stale silently, and the recipe and card can fall out of step with the code. Mitigation: re-run `eval_keyword.py` after any data refresh and update recipe and card in the same commit.
10. **Zero sponsorship can still be Apply.** For the scorer, sponsorship is a weighted vote, not a gate. With sponsorship p = 0 and a perfect fit, a synthetic test role scored exactly 0.300, the Apply threshold, and was recommended **Apply**, even though the profile requires sponsorship (break case B4, `reports/kalyan-k-break-predictions.md`). The "soft tier" demotion to Consider fires only when a sponsorship tier is written. This matters most for an F-1 student. Mitigation: always write a sponsorship tier, and never act on Apply for a role with no sponsorship evidence. Proposed fix, not built: make sponsorship a gate when the profile requires it.
11. **Unvalidated inputs.** The scorer checks only that a value is a number, not that it is in range.
    - A sponsorship "probability" of 1.7 was scored and labeled `record`, giving composite 0.835, above the 0.65 maximum any valid input can reach (break case B1).
    - A liveness factor of −0.5 printed a composite of −0.278, while the reason text said the closed gate "zeroes the composite" (break case B2).

    Source: `reports/kalyan-k-break-predictions.md`. Mitigation: check that every `p` and `factor` is between 0 and 1 before scoring. Input validation in the scorer is proposed, not built.
