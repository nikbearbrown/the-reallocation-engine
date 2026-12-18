# Health keyword filter — precision check (2026-12-15)

## Executive summary

**What this is:** a check on the word filter that guesses whether a technology company is really a health-care company. It compares 3 versions of the filter against a list of 64 companies, each labeled health or not-health.

**Why read it:** the original filter treated words like "media" as health words, so advertising and streaming companies landed on a health-tech shortlist. A stricter filter removes those, but can also remove real health companies. This shows the trade-off for each version.

**What it found:** Version v1 flagged 64, 14 of them not health (precision 0.781), and missed 0 of the 50 health companies. Version v2 flagged 33, 0 of them not health (precision 1.000), and missed 17 of the 50 health companies. Version v3 flagged 47, 1 of them not health (precision 0.979), and missed 4 of the 50 health companies. A person reviewed all 64 labels. This check cannot say how many health companies every version misses.

## Run record

- Command: `python scripts/contrib/2026fa/kalyan-karnati-pm-title-sponsor-scan/eval_keyword.py --run-date 2026-12-15`
- Run date: 2026-12-15
- Labels: `eval/fixtures/kalyan-k-healthtech-keyword-labels.csv` — 64 rows (50 health, 14 not-health)
  - label_source `model-inference, human-reviewed by Kalyan Karnati, 2026-12-15`: 59 rows
  - label_source `human-judgment, Kalyan Karnati, 2026-12-15`: 5 rows
- Source: `data/80-days-to-stay/80-days-csv/mapped_student_employment_targets_v3.csv` (industry, website); first row per company
- Network: none. Model calls: none.

## Results

| Version | Pattern | Matched | True positives | False positives | Precision | Labeled-health not matched |
|---|---|---|---|---|---|---|
| v1 | `health\|care\|med\|clinic\|patient\|thera\|pharm\|\brx\b\|rx\b\|diagnos\|hospital\|bio` | 64 | 50 | 14 | 0.781 | 0/50 |
| v2 | `\bmed(ical)?\b\|health\|clinic\|patient\|thera\|pharm` | 33 | 33 | 0 | 1.000 | 17/50 |
| v3 | `\bmed(ical)?\b\|health\|clinic\|patient\|thera\|pharm\|\bbio\|\brx\b\|care\b` | 47 | 46 | 1 | 0.979 | 4/50 |

### v1

- False positives: BORDERX LAB INC; CHARMED AI INC; GAMECHANGER MEDIA INC; INFORMED INC; INMARKET MEDIA LLC; LOOP MEDIA INC; MEDALLIA INC; MEDIAMATH INC; ODK MEDIA INC; OPEN ROAD INTEGRATED MEDIA INC; PARTICLE MEDIA INC; PIVOT BIO INC; PIXELOGIC MEDIA PARTNERS LLC; PROBIOTIC LABS INC
- Labeled-health companies not matched: (none)

### v2

- False positives: (none)
- Labeled-health companies not matched: AKOYA BIOSCIENCES INC; AVAIL MEDSYSTEMS INC; BIOME ANALYTICS INC; CAPITAL RX INC; CAREDOX INC; GINKGO BIOWORKS INC; IDEAYA BIOSCIENCES INC; INTELYCARE INC; IOTA BIOSCIENCES INC; LEVITASBIO INC; MEETCAREGIVERS INC; MERIDIAN BIOTECH LLC; NIMBLE RX INC; PACIFIC BIOSCIENCES OF CALIFORNIA INC; PRELLIS BIOLOGICS INC; Q BIO INC; SLINGSHOT BIOSCIENCES INC

### v3

- False positives: PIVOT BIO INC
- Labeled-health companies not matched: AVAIL MEDSYSTEMS INC; CAREDOX INC; LEVITASBIO INC; MEETCAREGIVERS INC

## Limitations

- This is PRECISION on the 64 keyword-health companies with H-1B records that v1 matched. It cannot measure RECALL: health companies that no pattern matched were never labeled.
- "Labeled-health not matched" counts health companies lost relative to the labeled set (v1's matches). It is not recall: health companies outside that set are unlabeled and uncounted.
- Labels are only as good as their review; rows marked `human-judgment` are the reviewer's call, rows marked `model-inference, human-reviewed` are model labels a person accepted.
- The PM-title patterns are not evaluated here; this report covers the health keyword only.
- Precision on 64 rows is a small sample; one relabel moves it by about 0.02.
