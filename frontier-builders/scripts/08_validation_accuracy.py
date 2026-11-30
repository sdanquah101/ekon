"""Section 5.2 step 5 and Section 10 pilot rule: accuracy of name-based gender
against the hand-checked sample, reported separately for women and men.

Stop-and-revise rule: if accuracy for women is below about 90% in a country,
revise the gender method before running the main analysis for that country.

Usage: python -I scripts/08_validation_accuracy.py
"""
import glob
import os

import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
rows = []
for f in sorted(glob.glob(os.path.join(ROOT, "coded", "gender_validation_*.csv"))):
    d = pd.read_csv(f, keep_default_na=False)
    v = d[d.verified_gender.isin(["F", "M"])]
    if v.empty:
        print(f"{os.path.basename(f)}: not yet hand-checked")
        continue
    cc = d.country.iloc[0]
    for sex in ["F", "M"]:
        s = v[v.verified_gender == sex]
        assigned = s[s.gender.isin(["F", "M"])]
        rows.append({
            "country": cc, "verified": sex, "n_verified": len(s),
            "share_coded_unknown": (s.gender == "unknown").mean(),
            "accuracy_among_assigned": (assigned.gender == sex).mean() if len(assigned) else None,
            "n_assigned": len(assigned),
        })
out = pd.DataFrame(rows)
if not out.empty:
    out["stop_and_revise"] = (out.verified == "F") & (out.accuracy_among_assigned < 0.90)
    out.to_csv(os.path.join(ROOT, "outputs", "tables", "gender_validation_accuracy.csv"), index=False)
    print(out)
