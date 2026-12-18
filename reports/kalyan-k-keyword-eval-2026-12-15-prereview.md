# Health keyword filter — precision check, v1 vs v2 (2026-12-15)

## Executive summary

**What this is:** a check on the word filter that guesses whether a technology company is really a health-care company. It compares the original filter with a stricter rewrite.

**Why read it:** the original filter treated words like "media" as health words, so advertising and streaming companies landed on a health-tech shortlist. A stricter filter removes those, but may also remove real health companies.

**What it found:** of the 64 companies the original filter flagged, 12 were not health companies (precision 0.812). The stricter filter flagged 33, with 0 non-health (precision 1.000), but it also dropped 19 of the 52 companies labeled as health. The labels are a model's guesses that a person has not yet reviewed, and this check cannot say how many health companies both filters miss.

## Run record

- Command: `python scripts/contrib/2026fa/kalyan-karnati-pm-title-sponsor-scan/eval_keyword.py`
- Run date: 2026-12-15
- Labels: `eval/fixtures/kalyan-k-healthtech-keyword-labels.csv` — 64 rows (52 health, 12 not-health); label_source `model-inference, pending human review`
- Source: `data/80-days-to-stay/80-days-csv/mapped_student_employment_targets_v3.csv` (industry, website); first row per company
- Network: none. Model calls: none.

## Results

| Version | Pattern | Matched | True positives | False positives | Precision | Labeled-health not matched |
|---|---|---|---|---|---|---|
| v1 | `health\|care\|med\|clinic\|patient\|thera\|pharm\|\brx\b\|rx\b\|diagnos\|hospital\|bio` | 64 | 52 | 12 | 0.812 | 0/52 |
| v2 | `\bmed(ical)?\b\|health\|clinic\|patient\|thera\|pharm` | 33 | 33 | 0 | 1.000 | 19/52 |

### v1

- False positives: BORDERX LAB INC; CHARMED AI INC; GAMECHANGER MEDIA INC; INFORMED INC; INMARKET MEDIA LLC; LOOP MEDIA INC; MEDALLIA INC; MEDIAMATH INC; ODK MEDIA INC; OPEN ROAD INTEGRATED MEDIA INC; PARTICLE MEDIA INC; PIXELOGIC MEDIA PARTNERS LLC
- Labeled-health companies not matched: (none)

### v2

- False positives: (none)
- Labeled-health companies not matched: AKOYA BIOSCIENCES INC; AVAIL MEDSYSTEMS INC; BIOME ANALYTICS INC; CAPITAL RX INC; CAREDOX INC; GINKGO BIOWORKS INC; IDEAYA BIOSCIENCES INC; INTELYCARE INC; IOTA BIOSCIENCES INC; LEVITASBIO INC; MEETCAREGIVERS INC; MERIDIAN BIOTECH LLC; NIMBLE RX INC; PACIFIC BIOSCIENCES OF CALIFORNIA INC; PIVOT BIO INC; PRELLIS BIOLOGICS INC; PROBIOTIC LABS INC; Q BIO INC; SLINGSHOT BIOSCIENCES INC

## Limitations

- This is PRECISION on the 64 keyword-health companies with H-1B records that v1 matched. It cannot measure RECALL: health companies that neither pattern matched were never labeled. Labels are model inference, pending human review.
- "Labeled-health not matched" counts health companies lost relative to the labeled set (v1's matches). It is not recall: health companies outside that set are unlabeled and uncounted.
- v2's PM-title pattern is not evaluated here; this report covers the health keyword only.
- Precision on 64 rows is a small sample; one relabel moves it by about 0.02.
