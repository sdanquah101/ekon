"""Section 5.2 step 5: draw the gender-validation sample (300 names per African country).

Writes coded/gender_validation_<CC>.csv for hand-checking. Coders fill
`verified_gender` (F, M or unknown) from public self-description (pronouns or
titles on a personal or institutional page) and record `evidence_url`.
These sheets hold names of real people: they are excluded from git.

Then run scripts/08_validation_accuracy.py.

Usage: python -I scripts/07_validation_sample.py
"""
import glob
import os

import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CODED = os.path.join(ROOT, "coded")
os.makedirs(CODED, exist_ok=True)
N = 300
SEED = 20261130

d = pd.read_parquet(os.path.join(ROOT, "clean", "authorships.parquet"),
                    columns=["country", "author_id", "local", "gcode", "p_female", "gender_src", "gender"])
d = d[d.country.isin(["GH", "NG", "KE", "RW", "ZA"])]
d = d[d.local & d.author_id.notna()].drop_duplicates(["country", "author_id"])

# names come from the raw extract; join on author ID only here
names = []
for cc in ["GH", "NG", "KE", "RW", "ZA"]:
    files = glob.glob(os.path.join(ROOT, "raw", "openalex", f"{cc}_years", "*.parquet")) or \
        [os.path.join(ROOT, "raw", "openalex", f"{cc}.parquet")]
    n = pd.concat([pd.read_parquet(f, columns=["author_id", "given"]) for f in files])
    names.append(n.dropna().drop_duplicates("author_id").assign(country=cc))
names = pd.concat(names)

for cc, g in d.groupby("country"):
    if cc not in {"GH", "NG", "KE", "RW", "ZA"}:
        continue
    # sample includes names the dictionary coded "unknown", so coverage can be checked too
    s = g.sample(n=min(N, len(g)), random_state=SEED).merge(names, on=["country", "author_id"], how="left")
    s["openalex_url"] = "https://openalex.org/" + s.author_id
    s["verified_gender"] = ""
    s["evidence_url"] = ""
    s["coder"] = ""
    s["date_checked"] = ""
    cols = ["country", "author_id", "openalex_url", "given", "gcode", "p_female", "gender_src",
            "gender", "verified_gender", "evidence_url", "coder", "date_checked"]
    s[cols].to_csv(os.path.join(CODED, f"gender_validation_{cc}.csv"), index=False)
    print(cc, len(s))
