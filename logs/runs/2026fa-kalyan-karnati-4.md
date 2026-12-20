## 2026-12-16 — healthtech-pm-sponsor-triage run 4 (scorer fix: phantom liveness)

- **Recipe:** recipes/cases/2026fa/kalyan-karnati-healthtech-pm-sponsor-triage.md (v0.2.0, DRAFT): Stop conditions "never omit the `liveness` object"; card failure mode #5 "Phantom liveness (contract violation)".
- **Approval for a core-file edit:** Kalyan Karnati approved editing the core file `scripts/score/role-scorer.mjs` for this fix on 2026-12-16, after reviewing the proposed test and fix. Decisions recorded with that approval:
  - (1) add a second negative-control mutant that restores `|| SRC.record` for liveness;
  - (2) add fixture G11 (liveness `your-input`) and treat liveness that is missing OR `your-input` as unchecked;
  - (3) leave timeline unchanged and log it as a known limitation.
- **Inputs:** scripts/score/fixtures/gate-cases.json. All cases are synthetic test vectors with no real company data. There were 10 cases before this run and 12 after. Pre-check: none of G1–G9 uses `your-input` for liveness (all use `record`), so the G11 rule changes no existing case.
- **Commands:**
  1. `npm run score:gates` before the fix → reports/kalyan-k-gate-harness-before-fix.txt
  2. `npm run score:gates` after the fix → reports/kalyan-k-gate-harness-after-fix.txt
  3. `npm run verify`
  4. `npm run doctor`
- **Changes:**
  - `scripts/score/fixtures/gate-cases.json`: added two cases.
    - G10-liveness-missing-never-apply: G6's votes with no liveness field.
    - G11-liveness-your-input-never-apply: G6's votes with liveness `{factor 1, source your-input}`.
  - `scripts/score/gate-harness.mjs`:
    - new expectation keys `gate_source` and `recommendation_not`;
    - the negative control now runs a list of mutants: the existing `gate-as-vote` mutant, plus the new `phantom-liveness` mutant, which restores `|| SRC.record` and removes the unchecked-liveness cap.
  - `scripts/score/role-scorer.mjs`:
    - new source label `SRC.missing = 'missing'`;
    - a missing liveness factor keeps the multiplier 1 but is labeled `missing`;
    - liveness that is `missing` or `your-input` is unchecked: an above-threshold role becomes Consider, with the reason "liveness not checked (source: …) — never Apply until the posting is checked".
    - Composite arithmetic is unchanged.
- **Result:**
  - Before the fix: RESULT FAIL (exit 1). Baseline 10 passed, 2 failed (of 12).
    - G10 → Apply; liveness source `record` (expected `missing`); reason "gates healthy".
    - G11 → Apply; reason "gates healthy".
    - The `phantom-liveness` mutant could not be built: 2/2 patterns not found, because the guard did not exist yet.
  - After the fix: RESULT PASS (exit 0). Baseline 12/12 passed, structural checks 3/3. G10 and G11 have composite 0.555 → Consider.
    - Negative control 2/2 mutants: `gate-as-vote` caught 5/5 (G1–G5); `phantom-liveness` caught 2/2 (G10, G11 → Apply under the mutant).
    - G1–G9 results are identical before and after.
  - `npm run verify`: conformance passed on all 1,120 files; manifest check passed with 3 warnings that predate this run (archive/, private/, data/ats/ not listed in .gitignore patterns as the manifest expects).
  - `npm run doctor`: environment runnable; no private paths are tracked.
- **Known limitation (not fixed, by decision):** timeline uses the same default pattern: `num(role.timeline?.factor) ?? 1`, labeled `your-input` when the field is missing. This was line 89 before the fix and is line 95 now. A missing timeline is scored as an open gate with no record behind it.
- **Open issues:**
  - The recipe's Stop conditions still say `role-scorer.mjs` (line 88) labels a missing liveness `record`. That stops being true with this fix, so the recipe and card are now out of step with the code (card failure mode #9, Drift). They need an update; edits under recipes/ need plan mode first.
  - The phantom-liveness guard keys on the source label only. A `liveness` object that claims `source: record` without a check behind it is still trusted (the harness says the same in "What this harness cannot verify").
  - Nothing committed.
- **Artifact change (2026-12-16, after the fix):** recipe and card brought in line with the scorer. Recipe v0.2.0 → v0.3.0; status DRAFT and `todos_open` 2 unchanged.
  - Recipe Stop conditions: the liveness bullet now describes the fixed behavior (`missing` label; `missing` / `your-input` capped at Consider; verified by G10/G11 and the `phantom-liveness` mutant). It keeps the rule to always write an explicit `liveness` object, because the guard checks only the source label. The "never Apply" bullet now notes that the scorer enforces it.
  - Logging template version changed from the stale `v0.1.0` to `v<recipe_version>`.
  - Card failure mode #5: marked fixed in code, guarded by two harness cases and a negative-control mutant. It names the remaining limit: a `record` liveness object with no real check behind it is still trusted.
  - Closes the open issue above ("recipe and card are now out of step with the code").
  - Approved by Kalyan Karnati (plan reviewed before editing). Nothing committed.
