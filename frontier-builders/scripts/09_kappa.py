"""Section 7 steps 4-5: inter-coder agreement for hand-coded datasets.

Compares two coders' sheets on a shared ID column and reports Cohen's kappa per
variable. Variables with kappa below 0.70 need a codebook revision and recoding.

Usage: python -I scripts/09_kappa.py coded/F_founders_coderA.csv coded/F_founders_coderB.csv founder_id
"""
import sys

import pandas as pd
from sklearn.metrics import cohen_kappa_score  # noqa: E402  (pip install scikit-learn)


def main(a, b, key):
    A = pd.read_csv(a, dtype=str, keep_default_na=False).set_index(key)
    B = pd.read_csv(b, dtype=str, keep_default_na=False).set_index(key)
    ids = A.index.intersection(B.index)
    skip = {"source_url", "notes", "coder", "date_coded", "name"}
    rows = []
    for col in A.columns.intersection(B.columns):
        if col in skip or col.endswith("_url"):
            continue
        x, y = A.loc[ids, col], B.loc[ids, col]
        rows.append({"variable": col, "n": len(ids), "agreement": (x == y).mean(),
                     "kappa": cohen_kappa_score(x, y) if x.nunique() + y.nunique() > 2 else None})
    out = pd.DataFrame(rows)
    out["revise"] = out.kappa < 0.70
    print(out.to_string(index=False))


if __name__ == "__main__":
    main(*sys.argv[1:4])
