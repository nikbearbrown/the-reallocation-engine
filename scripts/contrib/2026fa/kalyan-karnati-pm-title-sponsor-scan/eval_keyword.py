#!/usr/bin/env python3
"""eval_keyword.py — PROTOTYPE. Precision of the keyword-health lane, per keyword version.

Runs classify_lane() from pm_title_scan.py, under each keyword version, on every
company in the hand-labeled fixture, and counts how many matches are labeled
health (true positives) or not-health (false positives).

What this measures: PRECISION on the 64 keyword-health companies with H-1B
records that v1 matched in run 1. It cannot measure RECALL: health companies
that no pattern matched were never labeled. (The v2 and v3 patterns only match
text v1 also matches, so every v2/v3 match is labeled.)

Reads only local data (P2). Network: none.
  eval/fixtures/kalyan-k-healthtech-keyword-labels.csv     labels (label_source per row)
  data/80-days-to-stay/80-days-csv/mapped_student_employment_targets_v3.csv   industry + website per company

Usage:
  python3 eval_keyword.py [--run-date YYYY-MM-DD] [--report <path.md>]
"""
import argparse, csv, sys
from collections import Counter
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pm_title_scan import EIGHTY, HEALTH_KW_PATTERNS, KEYWORD_VERSIONS, ROOT, classify_lane

LABELS = ROOT / "eval/fixtures/kalyan-k-healthtech-keyword-labels.csv"
LIMITATION = ("This is PRECISION on the 64 keyword-health companies with H-1B records that v1 matched. "
              "It cannot measure RECALL: health companies that no pattern matched were never labeled.")

def load_labels(path=LABELS):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))

def load_companies(names, path=EIGHTY):
    """First row per company_name, matching how the run-1 shortlist was built."""
    found = {}
    with open(path, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            n = r.get("company_name") or ""
            if n in names and n not in found:
                found[n] = r
    return found

def label_sources(labels):
    """[(label_source, count)], most common first — the provenance of the labels."""
    return Counter(l["label_source"] for l in labels).most_common()

def evaluate(labels, companies, version):
    matched = [l for l in labels
               if (c := companies.get(l["company_name"])) is not None
               and classify_lane(c.get("industry"), c.get("company_name"), c.get("website"), version)
               == ("keyword-health", "model-inference")]
    tp = [l for l in matched if l["label"] == "health"]
    fp = [l for l in matched if l["label"] == "not-health"]
    matched_names = {l["company_name"] for l in matched}
    dropped = [l for l in labels if l["label"] == "health" and l["company_name"] not in matched_names]
    return {"version": version, "pattern": HEALTH_KW_PATTERNS[version].pattern,
            "matched": len(matched), "tp": len(tp), "fp": len(fp),
            "precision": len(tp) / len(matched) if matched else None,
            "fp_names": sorted(l["company_name"] for l in fp),
            "dropped_health": sorted(l["company_name"] for l in dropped)}

def fmt_p(p):
    return "n/a (0 matched)" if p is None else f"{p:.3f}"

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run-date", default=date.today().isoformat())
    ap.add_argument("--report", default=None, help="default: reports/kalyan-k-keyword-eval-<run-date>.md")
    a = ap.parse_args()
    report = Path(a.report) if a.report else ROOT / f"reports/kalyan-k-keyword-eval-{a.run_date}.md"
    command = "python " + " ".join([Path(sys.argv[0]).as_posix()] + sys.argv[1:])

    labels = load_labels()
    companies = load_companies({l["company_name"] for l in labels})
    missing = sorted({l["company_name"] for l in labels} - set(companies))
    n_health = sum(l["label"] == "health" for l in labels)
    results = [evaluate(labels, companies, v) for v in KEYWORD_VERSIONS]

    lines = [f"command:  {command}", f"run date: {a.run_date}",
             f"labels:   {LABELS.relative_to(ROOT).as_posix()} ({len(labels)} rows: "
             f"{n_health} health, {len(labels) - n_health} not-health)"]
    lines += [f"          label_source: {n} x {s}" for s, n in label_sources(labels)]
    lines.append(f"source:   {EIGHTY.relative_to(ROOT).as_posix()} (industry, website)")
    if missing:
        lines.append(f"WARNING: {len(missing)} labeled companies not found in source: {'; '.join(missing)}")
    lines.append("")
    for r in results:
        lines += [f"{r['version']}  pattern: {r['pattern']}",
                  f"    matched {r['matched']} | true positives {r['tp']} | false positives {r['fp']} | precision {fmt_p(r['precision'])}",
                  f"    false positives: {'; '.join(r['fp_names']) or '(none)'}",
                  f"    labeled-health rows not matched (lost vs the labeled set, NOT recall): "
                  f"{len(r['dropped_health'])}/{n_health}"]
        if r["dropped_health"]:
            lines.append(f"    not matched: {'; '.join(r['dropped_health'])}")
    lines += ["", "LIMITATION: " + LIMITATION]
    print("\n".join(lines))

    report.parent.mkdir(parents=True, exist_ok=True)
    report.write_text(render_report(a.run_date, command, labels, n_health, missing, results), encoding="utf-8")
    print(f"\nwrote {report.relative_to(ROOT).as_posix() if report.is_relative_to(ROOT) else report}")

def render_report(run_date, command, labels, n_health, missing, results):
    sources = label_sources(labels)
    reviewed = sum(n for s, n in sources if "human" in s)
    review_sentence = (f"A person reviewed {reviewed} of the {len(labels)} labels; "
                       f"the rest are a model's guesses that no person has reviewed."
                       if reviewed < len(labels) else
                       f"A person reviewed all {len(labels)} labels.")
    per_version = " ".join(
        f"Version {r['version']} flagged {r['matched']}, {r['fp']} of them not health "
        f"(precision {fmt_p(r['precision'])}), and missed {len(r['dropped_health'])} of the {n_health} health companies."
        for r in results)
    md = [f"# Health keyword filter — precision check ({run_date})", "",
          "## Executive summary", "",
          "**What this is:** a check on the word filter that guesses whether a technology company is really a "
          f"health-care company. It compares {len(results)} versions of the filter against a list of "
          f"{len(labels)} companies, each labeled health or not-health.", "",
          "**Why read it:** the original filter treated words like \"media\" as health words, so advertising and "
          "streaming companies landed on a health-tech shortlist. A stricter filter removes those, but can also "
          "remove real health companies. This shows the trade-off for each version.", "",
          f"**What it found:** {per_version} {review_sentence} "
          "This check cannot say how many health companies every version misses.", "",
          "## Run record", "",
          f"- Command: `{command}`",
          f"- Run date: {run_date}",
          f"- Labels: `{LABELS.relative_to(ROOT).as_posix()}` — {len(labels)} rows ({n_health} health, "
          f"{len(labels) - n_health} not-health)"]
    md += [f"  - label_source `{s}`: {n} rows" for s, n in sources]
    md += [f"- Source: `{EIGHTY.relative_to(ROOT).as_posix()}` (industry, website); first row per company",
           "- Network: none. Model calls: none."]
    if missing:
        md.append(f"- WARNING: {len(missing)} labeled companies not found in source: {'; '.join(missing)}")
    md += ["", "## Results", "",
           "| Version | Pattern | Matched | True positives | False positives | Precision | Labeled-health not matched |",
           "|---|---|---|---|---|---|---|"]
    for r in results:
        md.append(f"| {r['version']} | `{r['pattern'].replace('|', chr(92) + '|')}` | {r['matched']} | {r['tp']} | "
                  f"{r['fp']} | {fmt_p(r['precision'])} | {len(r['dropped_health'])}/{n_health} |")
    for r in results:
        md += ["", f"### {r['version']}", "",
               f"- False positives: {'; '.join(r['fp_names']) or '(none)'}",
               f"- Labeled-health companies not matched: {'; '.join(r['dropped_health']) or '(none)'}"]
    md += ["", "## Limitations", "", f"- {LIMITATION}",
           "- \"Labeled-health not matched\" counts health companies lost relative to the labeled set (v1's matches). "
           "It is not recall: health companies outside that set are unlabeled and uncounted.",
           "- Labels are only as good as their review; rows marked `human-judgment` are the reviewer's call, "
           "rows marked `model-inference, human-reviewed` are model labels a person accepted.",
           "- The PM-title patterns are not evaluated here; this report covers the health keyword only.",
           "- Precision on 64 rows is a small sample; one relabel moves it by about 0.02."]
    return "\n".join(md) + "\n"

if __name__ == "__main__":
    main()
