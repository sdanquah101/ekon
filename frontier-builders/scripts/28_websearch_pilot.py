"""Ghana web-search enrichment pilot: combine batches, measure yield and cost,
and spot-check cited evidence.

Spot-check: 20 random cited URLs (seed 5) are fetched once (no excluded domains)
and checked for the firm's name, as a second-reader test that the evidence
exists and concerns the firm.

Writes coded/websearch_pilot/results.csv and outputs/tables/websearch_pilot_*.csv.

Usage: python -I scripts/28_websearch_pilot.py
"""
import glob
import os
import re

import pandas as pd
import requests

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = os.path.join(ROOT, "coded", "websearch_pilot")
EXCLUDED = re.compile(r"techcabal|techpoint\.africa|weetracker|techcrunch|substack\.com|crunchbase|linkedin|f6s\.com|pitchbook|"
                      r"zoominfo|dnb\.com|ghanayello|businessghana|yellowpages|ghanabusinessdirectory", re.I)

r = pd.concat([pd.read_csv(f, dtype=str, keep_default_na=False) for f in sorted(glob.glob(os.path.join(P, "results_batch_*.csv")))],
              ignore_index=True)
s = pd.read_csv(os.path.join(P, "sample.csv"), dtype=str, keep_default_na=False)
r = s[["firm_id", "sources", "status", "website"]].rename(columns={"status": "status_before"}).merge(r, on="firm_id", how="left")
r.to_csv(os.path.join(P, "results.csv"), index=False)
n = len(r)
num = lambda c: pd.to_numeric(r[c], errors="coerce")

yield_ = {
    "firms": n,
    "rows_returned": int(r.identity_confirmed.ne("").sum()),
    "identity_confirmed": int(r.identity_confirmed.eq("yes").sum()),
    "identity_ambiguous": int(r.identity_confirmed.eq("ambiguous").sum()),
    "identity_not_found": int(r.identity_confirmed.eq("no").sum()),
    "activity_described": int(r.activity.str.len().gt(3).sum()),
    "stem_yes": int(r.is_stem_firm.eq("yes").sum()), "stem_no": int(r.is_stem_firm.eq("no").sum()),
    "stem_unclear": int(r.is_stem_firm.eq("unclear").sum()),
    "funding_found": int(r.funding_found.eq("yes").sum()),
    "funding_found_new": int((r.funding_found.eq("yes") & s.funders.eq("").values).sum()),
    "status_dated_evidence": int(r.latest_activity_date.str.match(r"^\d{4}").sum()),
    "status_active_or_likely": int(r.status.isin(["active", "likely active"]).sum()),
    "status_closed_or_likely": int(r.status.isin(["closed", "likely closed"]).sum()),
    "status_unknown": int(r.status.eq("unknown").sum()),
    "founded_year_found": int(r.founded_year.str.match(r"^\d{4}").sum()),
    "excluded_domain_cited": int(r.evidence_urls.str.contains(EXCLUDED).sum()),
    "searches_total": int(num("searches_used").sum()), "pages_total": int(num("pages_read").sum()),
}
yield_["searches_per_firm"] = round(yield_["searches_total"] / n, 2)
yield_["pages_per_firm"] = round(yield_["pages_total"] / n, 2)
yield_["projected_searches_all_1004"] = round(yield_["searches_per_firm"] * 1004)
yield_["projected_pages_all_1004"] = round(yield_["pages_per_firm"] * 1004)
pd.Series(yield_).to_csv(os.path.join(ROOT, "outputs", "tables", "websearch_pilot_yield.csv"), header=["value"])
print(pd.Series(yield_).to_string())

# status before vs after
print(pd.crosstab(r.status_before, r.status).to_string())

# spot-check 20 cited URLs
urls = []
for _, x in r.iterrows():
    for u in str(x.evidence_urls).split():
        if u.startswith("http") and not EXCLUDED.search(u):
            urls.append((x.firm_id, x.firm_name, u))
sc = pd.DataFrame(urls, columns=["firm_id", "firm_name", "url"]).sample(min(20, len(urls)), random_state=5)
res = []
for _, x in sc.iterrows():
    try:
        resp = requests.get(x.url, timeout=20)
        text = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", resp.text)).lower()
        key = re.sub(r"\b(ltd|limited|ghana|gh|company|co)\b\.?", "", x.firm_name.lower()).strip().split()
        found = bool(key) and key[0] in text
        res.append({**x.to_dict(), "http": resp.status_code, "firm_name_on_page": found})
    except requests.RequestException as e:
        res.append({**x.to_dict(), "http": type(e).__name__, "firm_name_on_page": None})
sc = pd.DataFrame(res)
sc.to_csv(os.path.join(ROOT, "outputs", "tables", "websearch_pilot_spotcheck.csv"), index=False)
print(sc[["firm_name", "http", "firm_name_on_page"]].to_string(index=False))
