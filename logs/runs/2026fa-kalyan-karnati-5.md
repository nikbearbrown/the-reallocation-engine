## 2026-12-17 — healthtech-pm-sponsor-triage run 5 (honest run and break attempts)

- **Recipe:** recipes/cases/2026fa/kalyan-karnati-healthtech-pm-sponsor-triage.md (v0.3.0 at run time → v0.4.0 after this entry's doc changes, DRAFT).
- **Purpose:** feed the scorer and the health keyword filter deliberately bad inputs, with predictions written down before the run. Report findings; fix nothing.
- **Inputs (synthetic or fictional only, no real people or companies):**
  - eval/fixtures/kalyan-k-break-attempts.json: 6 roles. B1 p = 1.7; B2 liveness −0.5; B3 fake `record` liveness; B4 sponsorship p = 0; B5 timeline 0; B6 control.
  - eval/fixtures/kalyan-k-keyword-break-cases.txt: 11 fictional names, 9 intended non-health and 2 intended health (CardioSync, and the control Northbridge Medical Systems).
  - New script scripts/contrib/2026fa/kalyan-karnati-pm-title-sponsor-scan/break_keyword.py prints the v1/v3 classification and the matched text.
- **Predictions:** written 2026-12-16 before the run, in reports/kalyan-k-break-predictions.md (model judgment).
- **Commands (run by Kalyan Karnati in their own terminal, Windows PowerShell 5.1, 2026-12-17):**
  ```powershell
  $d = Get-Date -Format yyyy-MM-dd
  $out = "reports/kalyan-k-honest-run-$d.txt"
  "=== role-scorer break attempts B1-B6 ($d) ===" | Tee-Object -FilePath $out
  npm run score -- eval/fixtures/kalyan-k-break-attempts.json --out-dir output/kalyan-k-break-run --md output/kalyan-k-break-run/role-scores.md | Tee-Object -FilePath $out -Append
  Get-Content output/kalyan-k-break-run/role-scores.md -Encoding UTF8 | Tee-Object -FilePath $out -Append
  "=== break_keyword.py: v1 vs v3 ===" | Tee-Object -FilePath $out -Append
  python scripts/contrib/2026fa/kalyan-karnati-pm-title-sponsor-scan/break_keyword.py | Tee-Object -FilePath $out -Append
  ```
- **Outputs:**
  - reports/kalyan-k-honest-run-2026-12-17.txt: captured output, **not hand-edited**.
  - output/kalyan-k-break-run/role-scores.{json,md}: gitignored.
  - reports/kalyan-k-break-predictions.md: Actual and Match? columns filled in, plus a Findings section.
- **Result:**
  - Scorer: Apply 4 · Consider 0 · Skip 2 (skip 33%, flagged "check the inputs").
    - B1 0.835 Apply
    - B2 −0.278 Skip (gated)
    - B3 0.555 Apply
    - B4 0.300 Apply
    - B5 0.000 Skip (gated)
    - B6 0.555 Apply
  - Keyword: classified health v1 9/11, v3 7/11.
  - Predictions matched: 6/6 scorer cases, 11/11 keyword rows, and both summary lines.
- **Findings (none fixed; scorer and keyword code unchanged):**
  1. B1: out-of-range input (p = 1.7) is scored, not rejected. The composite of 0.835 exceeds the 0.65 maximum any valid input can reach.
  2. B2: negative liveness gives a negative composite (−0.278) in the report. The decision is correct but the number is invalid, and the reason text says the gate "zeroes the composite" next to −0.278.
  3. B3: a fake `record` liveness is indistinguishable from a checked one (its row is identical to the B6 control). Known limit.
  4. B4: zero sponsorship gives Apply (0.300) although the profile requires sponsorship. This is the most serious finding for F-1 users. Proposal: make sponsorship a gate when the profile requires it.
  5. Keyword v3:
     - false positives on prefix/suffix/substring matches (Biograph, Daycare, Therapod, Pharmhouse) and on whole health words in non-health names (Medical Media, Health Club);
     - misses CardioSync;
     - v3 did reject v1's mid-word matches (CareerBuilder, Remedial). RxJS fooled neither version.
- **Encoding note:** line 6 of the honest-run file shows garbled symbols (Γ£ô, ΓåÆ, ┬╖). Windows PowerShell 5.1 mangled the scorer's ✓ → · characters as they passed through the terminal into Tee-Object. The numbers are intact, and the same summary appears correctly in the report table in that file. The file was not hand-edited.
- **Artifact changes (approved by Kalyan Karnati after reviewing the plan, 2026-12-17):**
  - Card:
    - failure mode #3 renamed to "Partial word boundaries" and rewritten. The old text said v3 "matches whole words only", which was false: `\bbio` is word-start, `care\b` is word-end, and `health|clinic|patient|thera|pharm` are unanchored. The new text cites the break cases.
    - new #10 "Zero sponsorship can still be Apply" (B4).
    - new #11 "Unvalidated inputs" (B1/B2).
    - Numbering now runs 1–11.
  - Recipe v0.3.0 → v0.4.0 (status DRAFT, `todos_open` 2 unchanged):
    - Workflow step 3 reasoning now describes the per-term anchors.
    - The false-match note now cites the break cases.
    - New limitation bullet for the break-case results.
    - Two new stop conditions: zero sponsorship is never Apply (B4), and every `p`/`factor` must be in [0, 1] before scoring (B1/B2).
- **Open issues:**
  - Proposed, not built: a sponsorship gate for profiles that need sponsorship, and range validation in the scorer. Each should be pinned by a harness case first.
  - B3 (a trusted `record` label) has no code-level fix in view.
  - Nothing committed.
