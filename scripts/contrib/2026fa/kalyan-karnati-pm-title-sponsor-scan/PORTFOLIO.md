# PM Sponsor Check — Case Study

**Kalyan Venkata Swamy Karnati** · Product Manager candidate · December 2026
**Demo:** [Pull request #94](https://github.com/nikbearbrown/the-reallocation-engine/pull/94) · [README](README.md) · [Evidence reports](../../../../reports/)

## The problem

An early-career international product manager looking at health-tech companies has to answer one question before spending a day on an application: *does this company sponsor work visas for product managers?*

Public tools answer a different question: *does this company sponsor anyone?* That gap is expensive. Engineers dominate sponsorship records, so a company can look like a strong sponsor and still have no record of sponsoring a PM. The data makes it worse in three ways:

- **Titles are truncated.** The sponsorship dataset stores only a short "top titles" list per company, with no occupation codes. Of 352 health-related sponsors, 216 list just one title.
- **Health-tech companies hide under "technology."** 64 sponsoring health-tech companies, including Cohere Health and Hinge Health, filed their funding under technology or "Other" categories. A health-only filter silently drops them.
- **PM has no occupation code of its own.** Depending on which code an employer files under, the national wage benchmark moves by about $70K ($101,190 to $171,200).

The result: of 352 health-related sponsors, only 9 list a product-management title at all, and a student cannot easily tell which of the other 343 are worth their time.

## What I built

A contribution to the Reallocation Engine, an open-source job-search system for international students, in three parts:

1. **A tested scan** that finds health-tech sponsors in two lanes (official health categories, plus a keyword lane for companies filed under technology), detects PM titles, and labels every row as either taken from the record or inferred.
2. **A fix to the engine's role scorer** so that a job posting nobody checked can never be recommended "Apply," with test cases that prove the fix.
3. **A two-customer pair:** instructions for the AI agent that runs the workflow, and a human-facing card listing 11 named failure modes.

```mermaid
flowchart LR
  A[Scan: health lanes + PM titles] --> B[Human review of keyword matches]
  B --> C[Liveness check on the company's own job board]
  C --> D[Scorer with gates]
  D --> E[Human keep / skip decision]
```

Every step either produces a labeled, traceable output or stops for a person.

## The measurable improvement

**The headline: the scorer no longer recommends unchecked jobs.**

The engine's scorer treated a missing posting check as "checked": it printed `liveness 1 [record]` for a check that never ran. So a role whose posting might already be closed could come out "Apply." The engine's existing test harness had 10 cases, all passing, but none tested a missing check, so the bug was invisible.

I added two test cases, G10 (no liveness check) and G11 (a self-reported check). **Before my fix, both came out Apply. After it, both are capped at Consider**, and the harness passes **12 of 12**. I also added a "negative control" mutant that reintroduces the bug, and the harness catches it, so the bug cannot quietly come back.

**Supporting result: keyword precision.** I measured the health-company keyword filter against 64 companies I reviewed by hand:

| Version | Precision | Health companies lost (of 50) |
|---|---|---|
| Original | 0.781 | 0 |
| Strict | 1.000 | 17 |
| **Recommended** | **0.979** | **4** |

The strict version had perfect precision but threw away 17 real health companies, including two of the three keyword-lane companies with a PM title. I chose the recommended version because it removes almost all the noise while keeping the companies the tool exists to find. **Recall is not measured**: health companies that no pattern matched were never labeled.

## Verified vs. inferred

- **Verified (record):** sponsorship counts, approval rates, sponsored titles and funding filings, read directly from the public dataset.
- **Inferred, then reviewed by me:** whether a keyword-matched company is really health-tech.
- **My own input:** sponsorship tiers, fit and timeline, labeled as mine everywhere they appear.
- **Observed but not saved:** two job pages I checked by hand. They are labeled "manual observation, page not saved," not presented as records.

Every number in this project traces to a script and a file, listed in a signed attestation.

## Failure modes and limits

The card names 11 failure modes. The most important:

- **The limitation it cannot verify:** if a company doesn't list a PM title, the tool cannot tell whether it has never sponsored one. The title list is truncated. Only the raw Department of Labor filing data could answer that, and it is not ingested.
- **Zero sponsorship can still score "Apply."** In a deliberate break test, a role with zero sponsorship chance scored 0.300, exactly the Apply threshold, even for a profile that requires sponsorship. Found and documented; the proposed fix (making sponsorship a gate) is not built.
- **Unvalidated inputs.** An impossible sponsorship value of 1.7 was scored instead of rejected.
- **Partial word matching.** The keyword filter still matched names like "Daycare Robotics" and "Biograph Films."

## How I worked

The product-judgment signal in this project is less what I built than how I checked it.

- **I caught my own overclaims.** My card said the keyword filter "matches whole words only." A deliberate break test showed that was false. My card and recipe also said "every PM title is senior"; tracing the numbers for the attestation showed 3 of the 9 are not. I corrected both rather than leaving confident wrong claims in place.
- **Predictions first.** Before running six scorer attacks and eleven keyword attacks, I wrote down what I expected. All 17 predictions matched, which told me I understood the system's failure modes, not just its happy path.
- **Gates, not votes.** I reported the zero-sponsorship bug instead of quietly tuning the scoring to hide it, and kept a human decision at the end of every run.
- **Privacy by design.** I built on a fresh branch so my personal job-search files never entered the contribution, and removed them from my public fork once the assignment that required them was graded.

## Try it in under a minute

From a clone of the branch `contrib/kalyan-k-pm-sponsor-check` (no API key or AI model needed):

```
python -m unittest discover -s scripts/contrib/2026fa/kalyan-karnati-pm-title-sponsor-scan -v
npm run score:gates
```

The first runs 17 unit tests on the scan logic. The second runs the scorer's gate harness, including my G10/G11 cases: expect `12 passed, 0 failed` and `negative control: PASS`.