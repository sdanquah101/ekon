"""Q2 repeated for local authors only (robustness: "local authors only").

In African countries many frontier papers (by citation or venue) are
international collaborations led from abroad, so the all-author Q2 table mixes
local and foreign lead authors. Writes outputs/tables/q2_frontier_country_local.csv.

Usage: python -I scripts/06b_q2_local.py
"""
import importlib.util
import os

import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
spec = importlib.util.spec_from_file_location("an", os.path.join(ROOT, "scripts", "06_analysis.py"))
an = importlib.util.module_from_spec(spec)
spec.loader.exec_module(an)

d = pd.read_parquet(os.path.join(ROOT, "clean", "authorships.parquet"))
d = d[d.local]
rows = []
for fdef in ["frontier_score", "frontier_global", "frontier_venue"]:
    for (cc, fr), g in d.groupby(["country", fdef]):
        for step, s in an.steps(g).items():
            r = an.share(s).to_dict()
            r.update({"country": cc, "frontier_definition": fdef, "frontier": bool(fr), "step": step})
            rows.append(r)
q = pd.DataFrame(rows)
allsh = q[q.step == "1 all authors"].set_index(["country", "frontier_definition", "frontier"]).share_women
q = q.join(allsh.rename("share_all"), on=["country", "frontier_definition", "frontier"])
q["builder_ratio"] = q.share_women / q.share_all
q.to_csv(os.path.join(ROOT, "outputs", "tables", "q2_frontier_country_local.csv"), index=False)
print(q[q.step.str.startswith(("2", "3"))].pivot_table(
    index=["country", "frontier_definition"], columns=["step", "frontier"], values="share_women").round(3))
