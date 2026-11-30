"""Second-reader spot-check of the full web-search run: 40 random cited evidence URLs
(seed 11, excluded domains and the local NCA PDF skipped) are fetched once and checked for
the firm's distinctive name token. A miss is not proof of error (pages change, names are
abbreviated), so misses are listed for hand review.

Writes outputs/tables/websearch_full_spotcheck.csv.
Usage: python -I scripts/30_websearch_spotcheck.py
"""
import os
import re

import pandas as pd
import requests

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXCLUDED = re.compile(r"techcabal|techpoint\.africa|weetracker|techcrunch|substack\.com|crunchbase|linkedin|f6s\.com|"
                      r"pitchbook|zoominfo|dnb\.com|ghanayello|businessghana|yellowpages|ghanabusinessdirectory|"
                      r"nca\.org\.gh|disruptafrica|\.pdf", re.I)  # Disrupt Africa: no new requests (D-026)
STOP = r"\b(ltd|limited|ghana|gh|company|co|the|group|services?|solutions?|technolog\w*|systems?|enterprises?)\b\.?"
r = pd.read_csv(os.path.join(ROOT, "coded", "websearch_full", "results_all.csv"), dtype=str, keep_default_na=False)
r = r[r.identity_confirmed.eq("yes")]
urls = [(x.firm_id, x.firm_name, u) for _, x in r.iterrows() for u in x.evidence_urls.split()
        if u.startswith("http") and not EXCLUDED.search(u)]
sc = pd.DataFrame(urls, columns=["firm_id", "firm_name", "url"]).drop_duplicates("firm_id").sample(40, random_state=11)
out = []
for _, x in sc.iterrows():
    key = [t for t in re.sub(STOP, " ", re.sub(r"[^a-z0-9 ]", " ", x.firm_name.lower())).split() if len(t) >= 3][:1]
    try:
        resp = requests.get(x.url, timeout=20, headers={"User-Agent": "frontier-builders-research/1.0"})
        text = re.sub(r"\s+", "", re.sub(r"<[^>]+>", " ", resp.text)).lower()
        out.append({**x.to_dict(), "key": key[0] if key else "", "http": resp.status_code,
                    "name_on_page": bool(key) and key[0] in text})
    except requests.RequestException as e:
        out.append({**x.to_dict(), "key": key[0] if key else "", "http": type(e).__name__, "name_on_page": None})
out = pd.DataFrame(out)
out.to_csv(os.path.join(ROOT, "outputs", "tables", "websearch_full_spotcheck.csv"), index=False)
ok = out[out.http.eq(200)]
print(f"fetched 200: {len(ok)}/40; firm name on page: {int(ok.name_on_page.sum())}/{len(ok)}")
print(out[["firm_name", "key", "http", "name_on_page", "url"]].to_string(index=False))
