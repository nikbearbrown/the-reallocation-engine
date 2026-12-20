#!/usr/bin/env python3
"""break_keyword.py — PROTOTYPE. Adversarial names against the health keyword filter.

Prints, for each name in the break-cases file, whether the v1 and v3 health
keyword patterns from pm_title_scan.py classify it as health. It reports what
the patterns do; it does not say what is right (the intended truth is written
down beforehand in reports/kalyan-k-break-predictions.md).

Reads only a local fixture of FICTIONAL names. Network: none.
  eval/fixtures/kalyan-k-keyword-break-cases.txt

Usage:
  python3 break_keyword.py [--cases <path.txt>]
"""
import argparse, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pm_title_scan import HEALTH_KW_PATTERNS, ROOT, health_keyword_match

CASES = ROOT / "eval/fixtures/kalyan-k-keyword-break-cases.txt"
VERSIONS = ("v1", "v3")

def load_names(path=CASES):
    with open(path, encoding="utf-8") as f:
        return [ln.strip() for ln in f if ln.strip() and not ln.lstrip().startswith("#")]

def matched_text(name, version):
    """The substring the pattern matched, or '' if none (shown so a match can be explained)."""
    m = HEALTH_KW_PATTERNS[version].search(name)
    return m.group(0) if m else ""

def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--cases", type=Path, default=CASES)
    args = ap.parse_args()

    names = load_names(args.cases)
    width = max(len(n) for n in names)
    print(f"cases: {args.cases.name} ({len(names)} names, fictional)")
    print(f"{'name':<{width}}  " + "  ".join(f"{v:<22}" for v in VERSIONS))
    counts = {v: 0 for v in VERSIONS}
    for n in names:
        cells = []
        for v in VERSIONS:
            hit = health_keyword_match(n, v)
            counts[v] += hit
            cells.append(f"{'health' if hit else 'not-health':<10} {('[' + matched_text(n, v) + ']') if hit else '':<11}")
        print(f"{n:<{width}}  " + "  ".join(cells))
    print("classified health: " + ", ".join(f"{v} {counts[v]}/{len(names)}" for v in VERSIONS))

if __name__ == "__main__":
    main()
