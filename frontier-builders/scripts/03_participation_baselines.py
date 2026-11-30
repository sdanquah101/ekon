"""Workstream E: participation baselines from UNESCO UIS and the World Bank.

Writes raw/baselines/*.json (as downloaded) and clean/baselines.csv
(country, year, indicator, value) plus clean/baselines_gaps.csv.

Usage: python -I scripts/03_participation_baselines.py
"""
import json
import os
from datetime import datetime, timezone

import pandas as pd
import requests

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, "raw", "baselines")
os.makedirs(RAW, exist_ok=True)

ISO3 = {"GH": "GHA", "NG": "NGA", "KE": "KEN", "RW": "RWA", "ZA": "ZAF", "PT": "PRT", "CL": "CHL"}
UIS = {
    "FRESP.THC": "Researchers (headcount), % female",
    "FRESP.TFTE": "Researchers (FTE), % female",
    "FRESP.SP.THC.HIEDUSP": "Researchers in higher education (headcount), % female",
    "FGP.5T8.F500600700": "STEM tertiary graduates, % female",
}
WB = {"SE.TER.GRAD.FE.SI.ZS": "World Bank: female share of STEM tertiary graduates (%)"}

log = []
rows = []
for code, label in UIS.items():
    params = [("indicator", code)] + [("geoUnit", g) for g in ISO3.values()]
    r = requests.get("https://api.uis.unesco.org/api/public/data/indicators", params=params, timeout=120)
    r.raise_for_status()
    d = r.json()
    with open(os.path.join(RAW, f"uis_{code}.json"), "w") as f:
        json.dump(d, f)
    for rec in d.get("records", []):
        rows.append({"iso3": rec["geoUnit"], "year": rec["year"], "indicator": code,
                     "label": label, "value": rec["value"], "source": "UNESCO UIS",
                     "qualifier": rec.get("qualifier")})
    log.append({"source": "UNESCO UIS API", "indicator": code, "url": r.url,
                "date_utc": datetime.now(timezone.utc).isoformat()})

for code, label in WB.items():
    url = f"https://api.worldbank.org/v2/country/{';'.join(ISO3.values())}/indicator/{code}"
    r = requests.get(url, params={"format": "json", "per_page": 2000, "date": "2000:2025"}, timeout=120)
    r.raise_for_status()
    d = r.json()
    with open(os.path.join(RAW, f"wb_{code}.json"), "w") as f:
        json.dump(d, f)
    for rec in (d[1] if len(d) > 1 and d[1] else []):
        if rec["value"] is None:
            continue
        rows.append({"iso3": rec["countryiso3code"], "year": int(rec["date"]), "indicator": code,
                     "label": label, "value": rec["value"], "source": "World Bank",
                     "qualifier": None})
    log.append({"source": "World Bank API v2", "indicator": code, "url": r.url,
                "date_utc": datetime.now(timezone.utc).isoformat()})

df = pd.DataFrame(rows)
inv = {v: k for k, v in ISO3.items()}
df["country"] = df.iso3.map(inv)
df.sort_values(["indicator", "country", "year"]).to_csv(os.path.join(ROOT, "clean", "baselines.csv"), index=False)

# Record gaps (Workstream E step 2): which country x indicator has data in 2010-2025
gaps = []
for code in list(UIS) + list(WB):
    for cc in ISO3:
        s = df[(df.indicator == code) & (df.country == cc) & df.year.between(2010, 2025)]
        gaps.append({"indicator": code, "country": cc, "n_years_2010_2025": len(s),
                     "years": ",".join(str(y) for y in sorted(s.year)),
                     "latest_value": s.sort_values("year").value.iloc[-1] if len(s) else None})
pd.DataFrame(gaps).to_csv(os.path.join(ROOT, "clean", "baselines_gaps.csv"), index=False)
with open(os.path.join(RAW, "download_log.json"), "w") as f:
    json.dump(log, f, indent=2)
print(pd.DataFrame(gaps).pivot(index="country", columns="indicator", values="n_years_2010_2025"))
