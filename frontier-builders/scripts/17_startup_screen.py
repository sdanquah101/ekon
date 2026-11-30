"""Workstream F step 1: screen Disrupt Africa headlines and pre-code funding events.

No network access: works from clean/startup_headlines.csv only (D-026).
Pre-codes firm name, country, amount, round type and an exclusion flag by rule,
for hand review. Writes coded/F_headline_screen.csv.

Usage: python -I scripts/17_startup_screen.py
"""
import importlib.util
import os
import re

import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
spec = importlib.util.spec_from_file_location("startup_utils", os.path.join(ROOT, "scripts", "startup_utils.py"))
_u = importlib.util.module_from_spec(spec)
spec.loader.exec_module(_u)
country, amount_usd = _u.country, _u.amount_usd

RAISE = re.compile(r"\b(raises?|raised|secures?|secured|closes?|closed|bags?|lands?|nets?|scores?|snags?|receives?|gets?|wins?|"
                   r"pockets?|attracts?|completes?|announces?|extends?|tops up)\b", re.I)
EXCL = [
    (r"\bfund\b(?!ing)|\bfunds\b|fund II|fund I\b|VC firm|venture capital firm|\bLP\b", "fund"),
    (r"\bacquir|\bacquisition|\bmerge", "acquisition"),
    (r"applications? (?:open|close)|call for applications|\bcohort\b|\bselected\b|\bshortlist", "programme"),
    (r"partner(?:s|ship)? with|\bpartnership\b|\blicen[cs]e\b|\bcontract\b", "partnership"),
    (r"\binvests? in\b|\bleads?\b.*\bround\b", "investor-subject"),
]
ROUND = [(r"pre-seed", "pre-seed"), (r"pre-series a", "pre-Series A"), (r"\bseed\b", "seed"), (r"series a", "Series A"),
         (r"pre-series b", "pre-Series B"), (r"series b", "Series B"), (r"series c", "Series C"), (r"series d", "Series D+"), (r"\bdebt\b|\bloan\b|credit facility|debt financing", "debt"),
         (r"\bgrant\b", "grant"), (r"bridge", "bridge"), (r"\bequity\b", "equity (unspecified)")]
NAME = re.compile(r"^(?:[A-Z][\w’'.-]*(?:\s[A-Z][\w’'.-]*)?(?:'s|’s)\s|(?:Pan-)?African\s|[A-Z][a-z]+(?:an|ian|ese|ish|n)\s)?"
                  r"(?:[\w\s/&-]{0,40}?\b(?:start-?up|platform|firm|company|provider|fintech|healthtech|edtech|agritech|insurtech|proptech|"
                  r"logistics|mobility|e-commerce|marketplace|app|solution)s?\s)?"
                  r"(.+?)\s(?=" + RAISE.pattern + r")", re.I)

h = pd.read_csv(os.path.join(ROOT, "clean", "startup_headlines.csv"))
h["country"] = h.title.map(country)
h["amount_usd_headline"] = h.title.map(amount_usd)
h["raise_verb"] = h.title.str.contains(RAISE)
h["has_amount_or_round"] = h.amount_usd_headline.notna() | h.title.str.contains(r"pre-seed|seed|series|funding|investment|round|grant|debt", case=False)
cand = h[h.raise_verb & h.has_amount_or_round].copy()


def excl(t):
    return ";".join(lab for pat, lab in EXCL if re.search(pat, t, re.I))


def rnd(t):
    for pat, lab in ROUND:
        if re.search(pat, t, re.I):
            return lab
    return "unspecified"


def firm(t):
    m = NAME.match(t)
    return m.group(1).strip(" ,") if m else ""


cand["exclusion_flags"] = cand.title.map(excl)
cand["round_type"] = cand.title.map(rnd)
cand["firm_name_guess"] = cand.title.map(firm)
cand["in_ghana_window"] = cand.country.eq("Ghana")
cand["in_africa_window"] = cand.date.between("2023-01-01", "2024-07-31")
cand = cand[cand.in_ghana_window | cand.in_africa_window]
cand.to_csv(os.path.join(ROOT, "coded", "F_headline_screen.csv"), index=False)
print(len(h), "headlines;", len(cand), "funding-event candidates;",
      int(cand.in_ghana_window.sum()), "Ghana;", int(cand.in_africa_window.sum()), "in Africa-wide window")
print(cand.exclusion_flags.replace("", "none").value_counts().to_string())
