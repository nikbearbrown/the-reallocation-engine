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
- That a company found by keyword is really a health company.
- Which occupation code the employer will file your role under.
- Whether they sponsor now, for this team, or whether the posting is still open (unless the liveness check ran).
- What this employer will pay you.

## Annotated commands

Scan (offline; writes the shortlist and the SOC candidate table):

```bash
python3 scripts/contrib/2026fa/kalyan-karnati-pm-title-sponsor-scan/pm_title_scan.py --run-date 2026-10-09 --max-funding-age-days 730 --out-dir course/2026fa/submissions/kalyan-karnati/run-2026-10-09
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
2. **Keyword noise.** "med" matches "media". In run 1, 12 of 64 keyword rows were not health companies (10 of them "media" names). Mitigation: human review before scoring; tighten the regex.
3. **Truncated-title demotion.** A large sponsor whose PM filings are not in its short title list looks weaker than a small company that happens to list one PM. Mitigation: `not-in-top-titles` is never Avoid; the raw LCA lookup is the real fix.
4. **Phantom liveness.** The scorer treats a missing liveness field as "checked." Mitigation: always write it explicitly.
5. **SOC choice drives wage.** The same PM job can map to codes whose national medians differ by about $70K. Mitigation: the student chooses and records the code; nothing is defaulted.
6. **Seniority mismatch.** Every PM title in the sponsorship data is senior, and live postings often require 3+ years. An early-career PM can score well on sponsorship and still be unqualified. Mitigation: the experience gate.
7. **Stale aggregator copies.** Job aggregators kept copies of removed roles. Mitigation: check only the company's own board.
