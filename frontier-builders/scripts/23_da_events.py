"""STEM firm frame: firm events from cached Disrupt Africa headlines (Jan 2021 - Jul 2024).

No network access. From clean/startup_headlines.csv extracts:
  * funding events: firm, country, amount, round, and investors when the
    headline names them ("from X", "led by X", "backed by X");
  * closure events: "shuts down", "closes after failing", "enters administration",
    "liquidation", "winds down", "ceases operations".
Writes clean/da_firm_events.parquet.

Usage: python -I scripts/23_da_events.py
"""
import importlib.util
import os
import re

import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
spec = importlib.util.spec_from_file_location("u", os.path.join(ROOT, "scripts", "startup_utils.py"))
u = importlib.util.module_from_spec(spec)
spec.loader.exec_module(u)

RAISE = re.compile(r"\b(raises?|raised|secures?|secured|closes?|closed|bags?|lands?|nets?|receives?|gets?|pockets?|tops up|completes?)\b.*"
                   r"(\$|€|£|funding|investment|round|seed|series|grant|debt|capital|financing|facility)", re.I)
FUNDY = re.compile(r"\bfund\b(?!ing)|\bfunds\b|VC firm|venture capital firm|accelerator|programme|applications|cohort", re.I)
CLOSE = re.compile(r"shuts? down|shut down|closes? (?:its )?doors|closes after|winds? down|enters? (?:administration|liquidation)|"
                   r"ceases? operations|goes bust|collapses|insolven", re.I)
INV = re.compile(r"\b(?:from|led by|backed by|investment from|funding from)\s+([A-Z][\w&.’'-]*(?:\s(?:[A-Z][\w&.’'-]*|&|of|and))*?)"
                 r"(?=\s(?:to|for|as|in|at|and|amid|after|,)|,|$)", re.U)

h = pd.read_csv(os.path.join(ROOT, "clean", "startup_headlines.csv"))
rows = []
for _, r in h.iterrows():
    t = r.title
    ctry = u.country(t)
    if CLOSE.search(t):
        rows.append({"event": "closure", "firm_name": u.firm_from_title(re.sub(CLOSE, "raises", t, count=1)) or "",
                     "country": ctry, "date": r.date, "amount_usd": None, "investors": None, "headline": t, "url": r.url})
    elif RAISE.search(t) and not FUNDY.search(t):
        inv = INV.findall(t)
        rows.append({"event": "funding", "firm_name": u.firm_from_title(t), "country": ctry, "date": r.date,
                     "amount_usd": u.amount_usd(t), "investors": "|".join(inv) if inv else None, "headline": t, "url": r.url})
ev = pd.DataFrame(rows)
ev = ev[ev.firm_name.str.len() > 1]
ev.to_parquet(os.path.join(ROOT, "clean", "da_firm_events.parquet"), index=False)
print(ev.event.value_counts().to_string())
print("funding events naming investors:", int(ev.investors.notna().sum()))
print(ev[ev.event == "closure"][["date", "firm_name", "country", "headline"]].to_string(index=False)[:3000])
