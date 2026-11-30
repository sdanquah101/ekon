"""STEM firm frame: draw the precision-check sample (protocol rule 7).

100 random firms from the Ghana list and 100 from the Africa-wide 20,000
(seed 2026), with the evidence a coder sees. Coders fill `is_stem_firm`
(yes / no / unclear) and `reason`. Writes coded/stem_frame_qa_sample.csv.
`summarise` mode reads the coded file and reports precision with Wilson intervals.

Usage: python -I scripts/27_frame_qa_sample.py draw | summarise
"""
import os
import sys

import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SEED = int(os.environ.get("QA_SEED", "2026"))
FN = os.path.join(ROOT, "coded", os.environ.get("QA_FILE", "stem_frame_qa_sample.csv"))

if sys.argv[1] == "draw":
    gh = pd.read_csv(os.path.join(ROOT, "coded", "stem_firms_ghana.csv"), keep_default_na=False, dtype=str).sample(int(os.environ.get("QA_N", "100")), random_state=SEED).assign(list="ghana")
    af = pd.read_csv(os.path.join(ROOT, "coded", "stem_firms_africa_20k.csv"), keep_default_na=False, dtype=str).sample(int(os.environ.get("QA_N", "100")), random_state=SEED).assign(list="africa20k")
    s = pd.concat([gh, af])[["list", "firm_id", "firm_name", "country", "sector", "category", "selection_basis", "website",
                             "sources", "status"]]
    s["is_stem_firm"] = ""
    s["reason"] = ""
    s.to_csv(FN, index=False)
    print(len(s), "rows written")
else:
    s = pd.read_csv(FN, keep_default_na=False)
    rows = []
    for lst, g in list(s.groupby("list")) + [("both", s)]:
        n = g.is_stem_firm.isin(["yes", "no"]).sum()
        k = (g.is_stem_firm == "yes").sum()
        p = k / n if n else np.nan
        z = 1.96
        den = 1 + z ** 2 / n
        c = (p + z ** 2 / (2 * n)) / den
        h = z * np.sqrt(p * (1 - p) / n + z ** 2 / (4 * n ** 2)) / den
        rows.append({"list": lst, "coded": len(g), "yes": int(k), "no": int(n - k), "unclear": int((g.is_stem_firm == "unclear").sum()),
                     "precision_excl_unclear": round(p, 3), "ci_low": round(c - h, 3), "ci_high": round(c + h, 3)})
    out = pd.DataFrame(rows)
    out.to_csv(os.path.join(ROOT, "outputs", "tables", "stem_frame_precision.csv"), index=False)
    print(out.to_string(index=False))
    for sb, g in s.groupby("selection_basis"):
        print(sb, (g.is_stem_firm == "yes").sum(), "/", g.is_stem_firm.isin(["yes", "no"]).sum())
