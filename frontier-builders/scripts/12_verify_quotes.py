"""Workstream I quality check: every coded text must appear verbatim in its source.

Each quoted text is split on "..." and every fragment of 4+ words must be found
in the source document's text (whitespace, hyphen line-breaks, quotes and case
normalised). Reports rows that fail.

Usage: python -I scripts/12_verify_quotes.py
"""
import os
import re
import subprocess

import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS = os.path.join(ROOT, "raw", "indicator_audit", "docs")
_cache = {}


def norm(s):
    s = s.replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"').replace("–", "-")
    s = re.sub(r"[^a-z0-9%$']+", " ", s.lower())
    return re.sub(r"\s+", " ", s).strip()


def doc_text(doc):
    if doc in _cache:
        return _cache[doc]
    pdf = os.path.join(DOCS, doc + ".pdf")
    xlsx = os.path.join(DOCS, doc + ".xlsx")
    if os.path.exists(pdf):
        t = subprocess.run(["pdftotext", pdf, "-"], capture_output=True, text=True).stdout
    elif os.path.exists(xlsx):
        import openpyxl
        ws = openpyxl.load_workbook(xlsx, read_only=True, data_only=True).worksheets[0]
        t = "\n".join(" ".join(str(c) for c in r if c is not None) for r in ws.iter_rows(values_only=True))
    else:
        t = ""
    # words split across lines: keep both the hyphenated and the joined form
    _cache[doc] = norm(t) + " || " + norm(re.sub(r"-\s*\n\s*", "", t))
    return _cache[doc]


def check(df, col, idcol):
    bad = []
    for _, r in df.iterrows():
        src = doc_text(r.document_id)
        if not src:
            bad.append((r[idcol], r.document_id, "source missing"))
            continue
        frags = [norm(f) for f in re.split(r"\.\.\.|…|;\s*e\.g\.|e\.g\.", r[col])]
        for f in frags:
            f = re.sub(r"^\(?[ivx]+\)\s*", "", f)
            if len(f.split()) >= 4 and f not in src and f.replace(" ", "") not in src.replace(" ", ""):
                bad.append((r[idcol], r.document_id, f[:90]))
    return bad


ind = pd.read_csv(os.path.join(ROOT, "coded", "I_indicators_coderA.csv"))
obj = pd.read_csv(os.path.join(ROOT, "coded", "I_objectives_coderA.csv"))
bad = check(ind, "indicator_text", "indicator_id") + check(obj, "objective_text", "objective_id")
print(f"{len(ind)} indicators, {len(obj)} objectives checked; {len(bad)} fragments not found")
for b in bad:
    print(" ", *b)
