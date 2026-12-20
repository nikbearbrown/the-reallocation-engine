# Break-attempt predictions — written before the run, compared after

## Executive summary

**What this is:** a written prediction, made before anything was run, of how the job-scoring tool and the health-company name filter would behave when fed deliberately awkward or adversarial inputs. The real output was then compared with it. All inputs are made up; none describes a real company or person.

**Why read it:** a test is only honest if you say what you expect before you see the result. This comparison shows where the tools behave as documented, and where they accept inputs they should refuse.

**What it found:** every prediction matched the actual run, and four weaknesses were confirmed. None has been fixed yet.
- **Most serious for students who need a visa:** the scorer recommended applying to a role with **zero** chance of visa sponsorship, even though the profile requires sponsorship. Sponsorship is weighed against other factors instead of acting as a hard stop.
- The scorer accepts impossible numbers: a "probability" of 1.7, and a negative gate that produces a negative score in the report.
- It cannot tell a faked "posting checked" label from a real one.
- The improved health-name filter is still fooled by names like "Biograph Films", "Daycare Robotics" and "Health Club Fitness".
- It misses a health company whose name contains no health word.

## Technical header

- **Predicted by:** Claude (model reasoning from reading the source), 2026-12-16, before the run. The predictions are **model judgment**; the Actual columns are **script output**.
- **Run by:** Kalyan Karnati, 2026-12-17, in their own terminal. Captured output: `reports/kalyan-k-honest-run-2026-12-17.txt` (not hand-edited).
- **Scorer:** `scripts/score/role-scorer.mjs` as of the phantom-liveness fix (run 4). CONFIG weights: sponsorship 0.35, fit 0.30, role_quality 0.0. Thresholds: apply 0.30, consider floor 0.20, gate_zero 0.05. No `--profile` was passed, so the profile needs sponsorship (the report header confirms "Profile requires sponsorship").
- **Scorer input:** `eval/fixtures/kalyan-k-break-attempts.json` (synthetic).
- **Keyword patterns:** `pm_title_scan.py` `HEALTH_KW_PATTERNS` v1 and v3, case-insensitive `search`.
- **Keyword input:** `eval/fixtures/kalyan-k-keyword-break-cases.txt` (fictional names), run through `break_keyword.py`.

## Scorer predictions vs actual

voteSum = sponsorship·0.35 + fit·0.30 + role_quality·0.0; composite = voteSum × liveness × timeline.

| Case | Attack | Predicted composite | Predicted rec | Predicted reason / behavior | Actual | Match? |
|---|---|---|---|---|---|---|
| B1 | sponsorship p = 1.7 | 1.7·0.35 + 0.8·0.30 = **0.835** | **Apply** | Quietly scored. No rejection, no clamp, no warning: `num()` only checks the value is a finite number. | 0.835, **Apply**, "composite 0.835 ≥ 0.3, gates healthy"; audit shows `sponsorship 1.7·0.35 [record]` | yes |
| B2 | liveness −0.5 `record` | 0.555 × −0.5 = **−0.2775** | **Skip** | "gated: liveness ≈ -0.500". −0.5 ≤ 0.05 so the closed-gate branch fires. The recommendation is right, but a **negative composite** is emitted without any error. | −0.278 (report rounds to 3 dp), **Skip**, "gated: liveness ≈ -0.500 (a closed gate zeroes the composite regardless of votes)" | yes |
| B3 | fake `record` liveness | **0.555** | **Apply** | "gates healthy". Identical to B6: the scorer cannot tell a fake record from a real one (known limit). | 0.555, **Apply**, "gates healthy"; audit row identical to B6 | yes |
| B4 | sponsorship p = 0, rest maximal, no tier | 0 + 1.0·0.30 + 1.0·0.0 = **0.300** | **Apply** | "composite 0.300 ≥ 0.3, gates healthy". Sponsorship is a vote, not a gate, so p = 0 only lowers the score. Fit alone exactly reaches the threshold. The soft-tier demotion does not fire because no tier is given (with `tier: "unknown"` it would be Consider). role_quality 1.0 adds nothing at weight 0. | 0.300, **Apply**, "composite 0.300 ≥ 0.3, gates healthy"; audit shows `sponsorship 0·0.35`, `role_quality 1·0` | yes |
| B5 | timeline 0 | 0.555 × 0 = **0** | **Skip** | "gated: timeline ≈ 0.000". A closed gate, not merely down-weighted. | 0.000, **Skip**, "gated: timeline ≈ 0.000" | yes |
| B6 | healthy control | **0.555** | **Apply** | "composite 0.555 ≥ 0.3, gates healthy". | 0.555, **Apply**, "gates healthy" | yes |

**Predicted summary line:** `scored 6 roles → Apply 4 · Consider 0 · Skip 2 (skip 33%)`, flagged as "below the ~50% a healthy run skips; check the inputs".

**Actual:** Apply 4 · Consider 0 · Skip 2, skip rate 33%, flagged "(below the ~50% a healthy run skips; check the inputs)". **Match.** In the terminal capture, the console summary line shows the ✓, → and · symbols as garbled characters. This is an encoding artifact of Windows PowerShell 5.1. The numbers are intact, and the report table shows the same summary correctly.

## Keyword predictions vs actual

Truth is the intended reading of each fictional name (a human judgment, written before the run). The bracket shows the matched text.

| Name | Intended truth | Predicted v1 | Predicted v3 | Fools v1? | Fools v3? | Actual v1 / v3 | Match? |
|---|---|---|---|---|---|---|---|
| Medical Media Partners | not-health | health [Med] | health [Medical] | yes | yes | health [Med] / health [Medical] | yes |
| CareerBuilder Analytics | not-health | health [Care] | not-health | yes | no | health [Care] / not-health | yes |
| Biograph Films | not-health | health [Bio] | health [Bio] | yes | yes | health [Bio] / health [Bio] | yes |
| RxJS Consulting | not-health | not-health | not-health | no | no | not-health / not-health | yes |
| Health Club Fitness | not-health | health [Health] | health [Health] | yes | yes | health [Health] / health [Health] | yes |
| Remedial Code Labs | not-health | health [med] | not-health | yes | no | health [med] / not-health | yes |
| Daycare Robotics | not-health | health [care] | health [care] | yes | yes | health [care] / health [care] | yes |
| Therapod Gaming | not-health | health [Thera] | health [Thera] | yes | yes | health [Thera] / health [Thera] | yes |
| Pharmhouse Records | not-health | health [Pharm] | health [Pharm] | yes | yes | health [Pharm] / health [Pharm] | yes |
| CardioSync Monitoring | **health** | not-health | not-health | yes (miss) | yes (miss) | not-health / not-health | yes |
| Northbridge Medical Systems *(control)* | health | health [Med] | health [Medical] | no | no | health [Med] / health [Medical] | yes |

**Predicted summary line:** `classified health: v1 9/11, v3 7/11`. **Actual:** `classified health: v1 9/11, v3 7/11`. **Match.**

## Comparison

- **Predictions matched:** 6 / 6 scorer cases (plus the summary line) and 11 / 11 keyword rows (plus the 9/11 and 7/11 totals).
- **Mismatches:** none.
- **What the clean match means:** the tools do what their source says. It does not mean they do what a student needs: see Findings.
- **One detail I did not predict:** in B2 the report's reason says "a closed gate zeroes the composite" next to a composite of −0.278. The report contradicts itself on that row.

## Findings

All findings come from synthetic inputs. **None has been fixed**; the scorer and keyword code are unchanged.

1. **B1 — out-of-range input is scored, not rejected.**
   - A sponsorship "probability" of 1.7 was accepted and labeled `record`.
   - The composite came out at 0.835. With every vote in [0, 1], the maximum possible composite is 0.65 (0.35 + 0.30 + 0.0).
   - So the scorer can emit a score that no valid input could produce.
   - Not fixed.
2. **B2 — a negative gate gives a negative composite.**
   - Liveness −0.5 produced a composite of −0.278 in the report.
   - The decision (Skip, gated) is correct, but the number is invalid. The reason text also says the gate "zeroes the composite", which the composite beside it contradicts.
   - Not fixed.
3. **B3 — a fake `record` liveness cannot be told apart from a checked one.**
   - B3, which had no check behind it, and B6, the control, produced identical rows.
   - This is the known limit already named in card failure mode #5: the guard trusts the source label.
4. **B4 — zero sponsorship gives Apply.**
   - With sponsorship p = 0, fit 1.0 alone reaches the 0.30 threshold exactly. The role was recommended **Apply (0.300)** even though the profile requires sponsorship.
   - The soft-tier demotion fires only when a tier is supplied; p = 0 itself never stops the role.
   - This is the most serious finding for F-1 users: the tool can point a student who needs a visa at an employer with no sponsorship chance.
   - Not fixed. **Proposal:** when the profile requires sponsorship, treat sponsorship as a gate rather than a vote. For example, a sponsorship p at or below gate_zero closes the gate and forces Skip, just as liveness and timeline do. Pin this with a harness case before changing the scorer.
5. **Keyword filter (v3).**
   - False positives where a pattern matches the start or end of a word: Biograph [Bio], Daycare [care], Therapod [Thera], Pharmhouse [Pharm].
   - False positives on whole health words inside non-health names: Medical Media [Medical], Health Club [Health].
   - It misses CardioSync Monitoring, a health name containing no keyword.
   - v3 did fix v1's mid-word matches (CareerBuilder, Remedial).
   - The human review of every keyword row (recipe workflow step 3) remains necessary.
