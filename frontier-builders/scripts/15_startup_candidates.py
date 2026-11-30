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

DEMONYM = {
    "Nigeria": r"Nigeria(?:'s|’s|n)?", "Kenya": r"Kenya(?:'s|’s|n)?", "South Africa": r"(?:SA(?:'s|’s)|South Africa(?:'s|’s|n)?)",
    "Egypt": r"Egypt(?:'s|’s|ian)?", "Ghana": r"Ghana(?:'s|’s|ian)?", "Rwanda": r"Rwanda(?:'s|’s|n)?",
    "Tunisia": r"Tunisia(?:'s|’s|n)?", "Morocco": r"Morocc(?:o(?:'s|’s)?|an)", "Uganda": r"Uganda(?:'s|’s|n)?",
    "Tanzania": r"Tanzania(?:'s|’s|n)?", "Ethiopia": r"Ethiopia(?:'s|’s|n)?", "Senegal": r"Senegal(?:'s|’s|ese)?",
    "Cote d'Ivoire": r"(?:Ivorian|C[oô]te d['’]Ivoire(?:'s|’s)?|Ivory Coast)", "Cameroon": r"Cameroon(?:'s|’s|ian)?",
    "Zambia": r"Zambia(?:'s|’s|n)?", "Zimbabwe": r"Zimbabwe(?:'s|’s|an)?", "Algeria": r"Algeria(?:'s|’s|n)?",
    "Botswana": r"Botswana(?:'s|’s)?", "Namibia": r"Namibia(?:'s|’s|n)?", "Malawi": r"Malawi(?:'s|’s|an)?",
    "Mozambique": r"Mozambi(?:que(?:'s|’s)?|can)", "Benin": r"Benin(?:'s|’s|ese)?", "Togo": r"Tog(?:o(?:'s|’s)?|olese)",
    "DR Congo": r"(?:DRC(?:'s|’s)?|Congolese)", "Sudan": r"Sudan(?:'s|’s|ese)?", "Somalia": r"Somali(?:a(?:'s|’s)?|land)?",
    "Mauritius": r"Mauriti(?:us(?:'s|’s)?|an)", "Madagascar": r"(?:Madagascar(?:'s|’s)?|Malagasy)",
    "Sierra Leone": r"Sierra Leone(?:'s|’s|an)?", "Liberia": r"Liberia(?:'s|’s|n)?", "Gambia": r"Gambia(?:'s|’s|n)?",
    "Mali": r"Mali(?:'s|’s|an)?", "Burkina Faso": r"Burkin(?:a Faso(?:'s|’s)?|abe)", "Niger": r"Niger(?:'s|’s|ien)",
    "Angola": r"Angola(?:'s|’s|n)?", "Libya": r"Libya(?:'s|’s|n)?", "Gabon": r"Gabon(?:'s|’s|ese)?",
    "Burundi": r"Burundi(?:'s|’s|an)?", "Pan-African": r"(?:Pan-African|African)",
}
FUND = re.compile(r"\b(rais|secur|clos|bag|land|net|scor|snag|receiv|gets?\b|fund|invest|back|grant|round|pre-seed|seed|series|capital|financ|\$|€|£)", re.I)
AMT = re.compile(r"(?:US)?\$\s?(\d+(?:[.,]\d+)?)\s?(k|m|bn|million|billion)?\b", re.I)


def country(t):
    for c, pat in DEMONYM.items():
        if re.search(r"\b" + pat + r"\b", t):
            return c
    return ""


def amount_usd(t):
    m = AMT.search(t)
    if not m:
        return None
    v = float(m.group(1).replace(",", ""))
    u = (m.group(2) or "").lower()
    return v * {"k": 1e3, "m": 1e6, "million": 1e6, "bn": 1e9, "billion": 1e9}.get(u, 1)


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
