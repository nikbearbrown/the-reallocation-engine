#!/usr/bin/env python3
"""pm_title_scan.py — PROTOTYPE (student contribution, not maintained, not adopted).

For a PM job-seeker targeting health-tech: which companies in the 80 Days data
show H-1B sponsorship *and* list a product-management title among their top
sponsored titles — and which health-tech companies does a Form D industry
filter silently drop?

Reads only local, committed data (P2). Network: none.
  data/80-days-to-stay/80-days-csv/mapped_student_employment_targets_v3.csv
  data/bls/compact/soc_occupation_compact.csv

Two lanes, labeled on every row:
  form-d-health   industry field is one of the five Form D health groups   -> record
  keyword-health  industry is Other Technology / Computers / Other, and the
                  company name or website matches a health keyword        -> model-inference
                  (a keyword match is a guess that the company is health-tech)

PM evidence per row:
  pm-title-listed   a PM title appears in top_job_titles_sponsored          -> record
  not-in-top-titles no PM title in the list. NOT evidence the company never
                    sponsored a PM: the field is a truncated "top titles" list.

Keyword versions (--keyword-version, default v1 = run-1 behavior):
  v1  health keyword  health|care|med|clinic|...|bio  (matches "media" via "med")
      PM title        product (manager|owner|management|lead)
  v2  health keyword  \bmed(ical)?\b|health|clinic|patient|thera|pharm
      PM title        v1 + "head of product" + "associate product"
  v3  health keyword  v2 + \bbio|\brx\b|care\b  (still no bare "med")
      PM title        same as v2

Importable: classify_lane(), health_keyword_match(), is_pm_title(), titles().

Usage:
  python3 pm_title_scan.py --run-date 2026-10-09 --out-dir <dir> [--keyword-version v1|v2|v3]
"""
import argparse, ast, csv, re, sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
EIGHTY = ROOT / "data/80-days-to-stay/80-days-csv/mapped_student_employment_targets_v3.csv"
SOC = ROOT / "data/bls/compact/soc_occupation_compact.csv"

HEALTH_GROUPS = {"Other Health Care", "Biotechnology", "Pharmaceuticals",
                 "Hospitals and Physicians", "Health Insurance"}
KEYWORD_GROUPS = {"Other Technology", "Computers", "Other"}
HEALTH_KW_PATTERNS = {
    "v1": re.compile(r"health|care|med|clinic|patient|thera|pharm|\brx\b|rx\b|diagnos|hospital|bio", re.I),
    "v2": re.compile(r"\bmed(ical)?\b|health|clinic|patient|thera|pharm", re.I),
    "v3": re.compile(r"\bmed(ical)?\b|health|clinic|patient|thera|pharm|\bbio|\brx\b|care\b", re.I),
}
PM_TITLE_PATTERNS = {
    "v1": re.compile(r"product\s+(manager|owner|management|lead)", re.I),
    "v2": re.compile(r"product\s+(manager|owner|management|lead)|head\s+of\s+product|associate\s+product", re.I),
}
PM_TITLE_PATTERNS["v3"] = PM_TITLE_PATTERNS["v2"]
KEYWORD_VERSIONS = tuple(HEALTH_KW_PATTERNS)
HEALTH_KW = HEALTH_KW_PATTERNS["v1"]   # run-1 names, kept for compatibility
PM_TITLE = PM_TITLE_PATTERNS["v1"]
# Candidate SOC codes a PM role may be filed under. This list is a HUMAN JUDGMENT
# (O*NET has no "Product Manager" occupation) and is printed as such.
PM_SOC_CANDIDATES = ["11-2021.00", "11-3021.00", "11-9111.00", "13-1111.00",
                     "15-1299.09", "15-1211.00", "15-2051.01"]

def titles(cell):
    if not cell:
        return []
    try:
        v = ast.literal_eval(cell)
        return [str(t).strip() for t in v] if isinstance(v, list) else [str(v)]
    except Exception:
        return [cell.strip()]

def health_keyword_match(text, version="v1"):
    """True if text (company name or website) matches the health keyword pattern."""
    return bool(HEALTH_KW_PATTERNS[version].search(text or ""))

def classify_lane(industry, name, website, version="v1"):
    """Return (lane, lane_source), or None if the company is out of scope (gate G1)."""
    ind = (industry or "").strip()
    if ind in HEALTH_GROUPS:
        return "form-d-health", "record"
    if ind in KEYWORD_GROUPS and (health_keyword_match(name, version) or health_keyword_match(website, version)):
        return "keyword-health", "model-inference"
    return None

def is_pm_title(title, version="v1"):
    """True if a sponsored job title is a product-management title (gate G3)."""
    return bool(PM_TITLE_PATTERNS[version].search(title or ""))

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run-date", required=True)
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--max-funding-age-days", type=int, default=None,
                    help="optional: mark rows whose latest Form D is older than N days")
    ap.add_argument("--keyword-version", choices=KEYWORD_VERSIONS, default="v1",
                    help="health-keyword and PM-title patterns (default v1 = run-1 behavior)")
    a = ap.parse_args()
    run = date.fromisoformat(a.run_date)
    out = Path(a.out_dir); out.mkdir(parents=True, exist_ok=True)

    rows, audit = [], {"total": 0, "form-d-health": 0, "keyword-health": 0,
                       "h1b_record": {"form-d-health": 0, "keyword-health": 0},
                       "pm_listed": {"form-d-health": 0, "keyword-health": 0},
                       "list_len_1": 0}
    with open(EIGHTY, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            audit["total"] += 1
            ind = (r.get("industry") or "").strip()
            name, web = r.get("company_name") or "", r.get("website") or ""
            lane_hit = classify_lane(ind, name, web, a.keyword_version)
            if lane_hit is None:
                continue
            lane, lane_src = lane_hit
            audit[lane] += 1
            appr = r.get("Total Approvals") or ""
            if appr == "" or float(appr) <= 0:
                continue                      # no sponsorship record -> not on this list
            audit["h1b_record"][lane] += 1
            tl = titles(r.get("top_job_titles_sponsored"))
            pm = [t for t in tl if is_pm_title(t, a.keyword_version)]
            if len(tl) == 1:
                audit["list_len_1"] += 1
            fd = r.get("latest_funding_date") or ""
            age = (run - date.fromisoformat(fd[:10])).days if fd[:10] else ""
            stale = "" if a.max_funding_age_days is None or age == "" else (
                "stale" if age > a.max_funding_age_days else "recent")
            if pm:
                audit["pm_listed"][lane] += 1
            rows.append({
                "company_name": name, "industry_form_d": ind, "lane": lane, "lane_source": lane_src,
                "h1b_total_approvals": int(float(appr)), "h1b_total_denials": int(float(r.get("Total Denials") or 0)),
                "approval_rate": r.get("Approval_Rate"), "median_salary_offered": r.get("median_salary_offered"),
                "pm_evidence": "pm-title-listed" if pm else "not-in-top-titles",
                "pm_titles_matched": "; ".join(pm), "n_titles_listed": len(tl),
                "latest_form_d_date": fd[:10], "form_d_age_days": age, "funding_recency": stale,
                "source_file": str(EIGHTY.relative_to(ROOT)), "run_date": a.run_date})
    rows.sort(key=lambda x: (x["pm_evidence"] != "pm-title-listed", -x["h1b_total_approvals"]))
    with open(out / "healthtech-pm-shortlist.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)

    soc_rows = []
    with open(SOC, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["onet_soc_code"] in PM_SOC_CANDIDATES:
                soc_rows.append({k: r[k] for k in ["onet_soc_code", "title", "annual_median_wage",
                                                     "employment", "job_zone", "cognitive_pivot_score"]})
    soc_rows.sort(key=lambda x: PM_SOC_CANDIDATES.index(x["onet_soc_code"]))
    for s in soc_rows:
        s["candidate_source"] = "your-input (human SOC judgment)"; s["values_source"] = str(SOC.relative_to(ROOT))
    with open(out / "pm-soc-candidates.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(soc_rows[0].keys())); w.writeheader(); w.writerows(soc_rows)

    pm_alt = 0
    with open(SOC, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if re.search(r"product manager", (r.get("title") or "") + " " + (r.get("alternate_titles_sample") or ""), re.I):
                pm_alt += 1
    p = lambda *x: print(*x, file=sys.stderr)
    p(f"companies scanned: {audit['total']}")
    for ln in ["form-d-health", "keyword-health"]:
        p(f"{ln}: in-lane {audit[ln]} | with H-1B record {audit['h1b_record'][ln]} | PM title listed {audit['pm_listed'][ln]}")
    p(f"shortlist rows (H-1B record, either lane): {len(rows)}")
    p(f"rows whose top-titles list has exactly 1 title: {audit['list_len_1']}/{len(rows)}")
    p(f"O*NET compact rows whose title/alternate-title sample contains 'product manager': {pm_alt}")
    p(f"wrote {out/'healthtech-pm-shortlist.csv'} and {out/'pm-soc-candidates.csv'}")

if __name__ == "__main__":
    main()
