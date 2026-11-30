"""Workstream F step 1: screen headlines for funding events and fetch candidate articles.

Recall-first screen of clean/startup_headlines.csv. Country is read from the
headline demonym; amount from "$Xm"-style figures. Candidates are:
  * Ghana: any funding headline naming Ghana, 2021-01 to 2026-10
  * Africa-wide: funding headlines 2024-01 to 2026-10 with a parsed amount
    >= US$1m, or no parsed amount (to be checked in the article)
Candidate articles are fetched (2 s between requests), raw HTML kept in
raw/startups/articles/, and the opening paragraphs written to
coded/F_candidates.csv for hand coding.

Usage: python -I scripts/15_startup_candidates.py
"""
import hashlib
import html
import os
import re
import time

import pandas as pd
import requests

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, "raw", "startups", "articles")
os.makedirs(RAW, exist_ok=True)

import importlib.util as _ilu
_spec = _ilu.spec_from_file_location("startup_utils", os.path.join(os.path.dirname(os.path.abspath(__file__)), "startup_utils.py"))
_u = _ilu.module_from_spec(_spec)
_spec.loader.exec_module(_u)
DEMONYM, FUND, AMT, country, amount_usd = _u.DEMONYM, _u.FUND, _u.AMT, _u.country, _u.amount_usd


h = pd.read_csv(os.path.join(ROOT, "clean", "startup_headlines.csv"))
h["country_guess"] = h.title.map(country)
h["amount_guess_usd"] = h.title.map(amount_usd)
h["funding_word"] = h.title.str.contains(FUND)
ghana = h.funding_word & (h.country_guess == "Ghana") & h.date.between("2021-01-01", "2026-10-31")
africa = h.funding_word & h.date.between("2024-01-01", "2026-10-31") & (h.amount_guess_usd.isna() | (h.amount_guess_usd >= 1e6))
h["list"] = ""
h.loc[africa & ~ghana, "list"] = "africa"
h.loc[ghana & ~africa, "list"] = "ghana"
h.loc[ghana & africa, "list"] = "africa+ghana"
cand = h[h.list != ""].copy()
print(f"{len(h)} headlines; {len(cand)} candidates "
      f"(ghana {int(ghana.sum())}, africa {int(africa.sum())})", flush=True)

rows = []
for _, r in cand.iterrows():
    fn = os.path.join(RAW, hashlib.sha1(r.url.encode()).hexdigest()[:16] + ".html")
    if not os.path.exists(fn):
        resp = None
        for attempt in range(6):
            try:
                resp = requests.get(r.url, timeout=60)
                time.sleep(5)
                if resp.status_code in (403, 429, 503):  # back off when the server asks
                    time.sleep(30 * 2 ** attempt)
                    continue
                break
            except requests.RequestException:
                time.sleep(15)
        if resp is None or resp.status_code != 200:
            print("not fetched:", r.url, getattr(resp, "status_code", None), flush=True)
            continue
        open(fn, "w", encoding="utf-8").write(resp.text)
    t = open(fn, encoding="utf-8", errors="ignore").read()
    body = t.split('class="entry-content', 1)[-1]
    paras = [html.unescape(re.sub("<[^>]+>", "", p)).strip() for p in re.findall(r"<p[^>]*>(.*?)</p>", body, re.S)]
    paras = [p for p in paras if len(p) > 40][:4]
    rows.append({**r.to_dict(), "excerpt": " ".join(paras)[:1500], "raw_file": os.path.basename(fn)})
out = pd.DataFrame(rows)
out.to_csv(os.path.join(ROOT, "coded", "F_candidates.csv"), index=False)
print(len(out), "candidate articles extracted")
