"""Workstream I step 2: high-recall candidate extraction for the indicator audit.

For every PDF in raw/indicator_audit/docs, extracts text page by page and keeps
each block of lines within +-2 lines of a gender term. Also writes the corpus
manifest (file, pages, SHA-256) to clean/indicator_corpus_files.csv.

Writes coded/I_candidates/<document_id>.txt for the coder to read.

Usage: python -I scripts/11_indicator_candidates.py
"""
import glob
import hashlib
import os
import re
import subprocess

import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS = os.path.join(ROOT, "raw", "indicator_audit", "docs")
OUT = os.path.join(ROOT, "coded", "I_candidates")
os.makedirs(OUT, exist_ok=True)
GENDER = re.compile(r"\b(wom[ae]n|girls?|gender|female|females|sex[- ]disaggregated|disaggregated by sex|"
                    r"by sex|sex and age|feminine|maternal|she-|women's|girls')\b", re.I)
STI = re.compile(r"\b(scien|technolog|innovat|research|stem|stemi|engineer|ict|digital|artificial intelligence|"
                 r"\bai\b|tvet|technical|r&d|patent|invent|startup|start-up|tech|computing|coding|mathemat)", re.I)

rows = []
import sys
PAT = sys.argv[1] if len(sys.argv) > 1 else "*"
for f in sorted(glob.glob(os.path.join(DOCS, PAT + ".pdf"))):
    if not os.path.exists(f):
        continue
    doc = os.path.splitext(os.path.basename(f))[0]
    sha = hashlib.sha256(open(f, "rb").read()).hexdigest()
    info = subprocess.run(["pdfinfo", f], capture_output=True, text=True).stdout
    pages = int(re.search(r"Pages:\s+(\d+)", info).group(1)) if "Pages:" in info else 0
    out = []
    n_blocks = n_sti = 0
    for p in range(1, pages + 1):
        t = subprocess.run(["pdftotext", "-layout", "-f", str(p), "-l", str(p), f, "-"],
                           capture_output=True, text=True).stdout
        lines = [re.sub(r"\s{3,}", "  |  ", ln.strip()) for ln in t.splitlines()]
        hits = [i for i, ln in enumerate(lines) if GENDER.search(ln)]
        if not hits:
            continue
        keep = set()
        for i in hits:
            keep.update(range(max(0, i - 2), min(len(lines), i + 3)))
        # merge into blocks
        block, prev = [], None
        blocks = []
        for i in sorted(keep):
            if prev is not None and i != prev + 1:
                blocks.append(block)
                block = []
            if lines[i]:
                block.append(lines[i])
            prev = i
        blocks.append(block)
        for b in blocks:
            if not b:
                continue
            txt = "\n".join(b)
            n_blocks += 1
            sti = bool(STI.search(txt))
            n_sti += sti
            out.append(f"--- p{p}{'' if sti else ' [no STI term]'}\n{txt}\n")
    with open(os.path.join(OUT, f"{doc}.txt"), "w") as fh:
        fh.write(f"# {doc}  pages={pages}  blocks={n_blocks}  with_STI_term={n_sti}\n\n" + "\n".join(out))
    rows.append({"document_id": doc, "file": os.path.basename(f), "pages": pages, "sha256": sha,
                 "gender_blocks": n_blocks, "gender_blocks_with_sti_term": n_sti})
if PAT == "*":
    pd.DataFrame(rows).to_csv(os.path.join(ROOT, "clean", "indicator_corpus_files.csv"), index=False)
print(pd.DataFrame(rows).to_string(index=False))
