"""Workstream F step 1: build the coded firm lists (Ghana; Africa-wide).

Inputs: coded/F_headline_screen.csv (Disrupt Africa headlines),
coded/F_ghana_press_candidates.csv (Ghana press search), coded/F_ghana_verification.csv.
Hand-coding decisions for headlines are in the dictionaries below; every
exclusion has a reason. Outputs:
  coded/F_firms_africa.csv, coded/F_firms_ghana.csv, outputs/tables/f_startup_list_summary.csv

Usage: python -I scripts/18_startup_lists.py
"""
import os
import re

import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TODAY = "2026-11-30"
CODER = "Claude (coder A)"

# ---- hand decisions on Disrupt Africa headlines (index in F_headline_screen.csv) ----
EXCLUDE = {
    28: "VC fund close", 39: "VC fund raise", 48: "VC fund raise", 50: "VC fund raise", 62: "VC fund close",
    108: "VC fund close", 111: "venture builder raising capital, not a startup round", 113: "aggregate report, not a round",
    117: "VC fund close", 128: "VC fund close", 131: "VC fund close", 132: "VC fund close", 139: "growth fund close",
    146: "fund raise", 148: "fund close", 154: "fund close", 155: "VC firm capital raise", 166: "loan guarantee commitment, not funding",
    171: "VC fund close", 180: "financier (MSME lender), not a startup", 181: "VC fund close", 201: "VC fund close",
    212: "fund close", 218: "VC fund close", 229: "VC fund close", 232: "VC fund close", 243: "VC fund close",
    244: "VC fund launch", 95: "no African country identifiable from the headline", 32: "award to several startups, no per-firm amount",
    94: "grants to several startups", 124: "programme awards to several startups", 179: "several winners",
    54: "advertorial, not a round", 82: "research report", 47: "firm closed down", 147: "firm closed down", 246: "firm closed down",
    149: "programme announcement", 158: "grant programme announcement", 126: "programme announcement", 208: "programme selection",
    222: "feature article", 265: "two firms, amounts undisclosed",
}
FIRM = {  # firm names where the headline pattern is irregular
    64: "42Markets Group", 92: "Moove", 109: "Moove", 219: "Moove", 156: "MNT-Halan", 264: "MNT-Halan", 26: "MNT-Halan",
    36: "Smile Identity", 258: "NALA", 186: "Lapaire", 45: "Nuru", 91: "Nuru", 60: "Altech Group", 136: "WATT",
}
TECH_UNKNOWN = {18: "solar micro-grid developer", 60: "energy access group", 136: "renewable energy company",
                151: "commodities exchange", 77: "digital bank (Tyme), large", 26: "fintech group, large"}
NOTES = {156: "securitisation (debt)", 264: "headline flag 'fund' refers to use of funds", 110: "headline flag 'fund' refers to use of funds",
         258: "Tanzania-founded; HQ outside Africa", 92: "Nigeria-founded; operations in Ghana", 159: "headline names individual investors (not recorded)",
         199: "headline names an individual investor (not recorded)", 15: "extension closing pre-Series A at $14.4m"}

SECTOR_WORDS = ["fintech", "insurtech", "prop-tech", "proptech", "agri-tech", "agritech", "e-health", "health", "ed-tech", "edtech",
                "e-commerce", "logistics", "mobility", "gaming", "HR", "recruitment", "talent", "cybersecurity", "security", "solar",
                "energy", "climate-tech", "climate", "AI", "deeptech", "ad-tech", "marketing", "retail-tech", "SaaS", "payments",
                "payment", "commerce", "diagnostics", "pharmacy", "pharma", "auto-tech", "electric", "e-bus", "earth observation",
                "construction", "fleet", "rewards", "trade finance", "invoice financing", "cold chain", "food", "home services",
                "travel-fintech", "Web3", "digital ID", "communication", "bill payment", "wealth", "neobanking", "electronics",
                "car", "breakdown", "fish farming", "commodities", "KYC", "group-buying"]


def sector(title):
    for w in SECTOR_WORDS:
        if re.search(r"\b" + re.escape(w) + r"\b", title, re.I):
            return w.lower()
    return "unspecified"


PREFIX = re.compile(r"^(?:Nigeria-founded|Tanzania-founded|Tunisia-born|Ivory Coast-based|DRC-based|SA-based|Africa-focused|Pan-African|"
                    r"[A-Z][\w’']*(?:\s[A-Z][\w’']*)?(?:'s|’s)|SA|Ivory Coast(?:'s|’s)?|[A-Z][a-z]+(?:an|ian|ese|n))\s", re.U)
DESCR = re.compile(r"^(?:(?:[\w&/-]+\s){0,5}?(?:startup|start-up|platform|marketplace|company|fintech|manager|app|"
                   r"insurtech|provider|tech))\s+", re.I)
VERB = re.compile(r"\s(?:raises?|secures?|closes?|bags?|lands?|nets?|announces?|tops up|receives?|gets?|wins?)\b", re.I)


def firm_from_title(t):
    s = PREFIX.sub("", t, count=1)
    for _ in range(2):  # "fintech startup Kwara" -> "startup Kwara" -> "Kwara"
        s = DESCR.sub("", s, count=1)
    m = VERB.search(s)
    return s[:m.start()].strip(" ,") if m else ""


h = pd.read_csv(os.path.join(ROOT, "coded", "F_headline_screen.csv"))  # row position = id used in the dictionaries
h.loc[h.title.str.contains(r"equity", case=False) & h.title.str.contains(r"debt", case=False), "round_type"] = "mixed (equity + debt)"
h.loc[156, "round_type"] = "debt"  # securitisation
h.loc[36, "country"] = "Pan-African"  # "Africa-focused"
h["firm_name"] = [FIRM.get(i, firm_from_title(t)) for i, t in zip(h.index, h.title)]
h["decision"] = ""
h.loc[h.amount_usd_headline.isna(), "decision"] = "exclude: amount not disclosed in headline"
h.loc[h.decision.eq("") & h.in_africa_window & ~h.in_ghana_window & (h.amount_usd_headline < 1e6), "decision"] = "exclude: below US$1m (Africa-wide threshold)"
for i, why in EXCLUDE.items():
    if i in h.index:
        h.loc[i, "decision"] = "exclude: " + why
h.loc[h.decision.eq(""), "decision"] = "include"
h["technology_based_product"] = ["unknown" if i in TECH_UNKNOWN else "yes" for i in h.index]
h["notes"] = [";".join(x for x in [NOTES.get(i, ""), TECH_UNKNOWN.get(i, "")] if x) for i in h.index]
h.to_csv(os.path.join(ROOT, "coded", "F_headline_decisions.csv"))

# ---- Africa-wide list -------------------------------------------------------
a = h[h.in_africa_window & h.decision.eq("include") & (h.amount_usd_headline >= 1e6)].copy()
africa = pd.DataFrame({
    "firm_name": a.firm_name, "country": a.country.replace({"Pan-African": "Pan-African (unspecified)"}),
    "sector": a.title.map(sector), "round_type": a.round_type, "amount_reported": a.amount_usd_headline,
    "currency": "USD", "amount_usd": a.amount_usd_headline, "announced_date": a.date,
    "technology_based_product": a.technology_based_product, "funding_threshold_met": "yes",
    "list_source": "Disrupt Africa headline", "list_source_url": a.url, "coding_basis": "headline",
    "coder": CODER, "date_coded": TODAY, "notes": a.notes, "headline": a.title})
africa["firm_id"] = "AF" + (africa.groupby(africa.firm_name.str.lower(), sort=False).ngroup() + 1).astype(str).str.zfill(4)
africa = africa[["firm_id"] + [c for c in africa.columns if c != "firm_id"]].sort_values(["announced_date", "firm_name"])
africa.to_csv(os.path.join(ROOT, "coded", "F_firms_africa.csv"), index=False)

# ---- Ghana list ---------------------------------------------------------------
g = pd.read_csv(os.path.join(ROOT, "coded", "F_ghana_press_candidates.csv"), dtype=str, keep_default_na=False)
v = pd.read_csv(os.path.join(ROOT, "coded", "F_ghana_verification.csv"), dtype=str, keep_default_na=False)
g["source_check"] = v.http.map(lambda x: "page re-read: firm and amount found" if x == "200" else
                               ("site refused this client (406); not re-read" if x == "406" else f"not re-read (HTTP {x})"))
g.loc[v.http.eq("200") & (v.firm_name_found.eq("False") | v.amount_found.eq("False")), "source_check"] = \
    "page re-read: name or amount differs in format (checked by hand: AppsNmobile spelling, CarePoint former name, Koa PDF)"
da_g = h[h.in_ghana_window & h.decision.eq("include")]
key = lambda name, date: (re.sub(r"[^a-z0-9]", "", name.lower())[:6], date[:7])
da_keys = {key(n, d) for n, d in zip(da_g.firm_name, da_g.date)}
g["disrupt_africa_headline_match"] = [key(n, d) in da_keys for n, d in zip(g.firm_name, g.announced_date)]
g.loc[g.disrupt_africa_headline_match & ~g.source_check.str.startswith("page re-read"), "source_check"] = "confirmed by Disrupt Africa headline"
g["verified_by_second_read"] = g.source_check.str.startswith(("page re-read", "confirmed")).map({True: "yes", False: "no"})
g.loc[g.firm_name.eq("Farm 360"), "notes"] += " | CHECK: source headline refers to a '$1M revenue mark'; may be revenue, not funding"
eur_gbp = g.currency.isin(["EUR", "GBP"])
g["funding_threshold_met"] = "yes"  # all USD rows >= 100k; EUR/GBP 100k exceeds US$100k throughout 2021-2026
g["include_in_analysis_list"] = (g.technology_based_product.eq("yes") & ~g.firm_name.eq("Farm 360")).map({True: "yes", False: "no"})
g = g.rename(columns={"source_url": "list_source_url", "country_hq": "country"})
g["list_source"] = "press/news search"
g["coding_basis"] = "article"
g["coder"] = CODER
g["date_coded"] = TODAY
g["firm_id"] = "GH" + (g.groupby(g.firm_name.str.lower().str.split(" ").str[0], sort=False).ngroup() + 1).astype(str).str.zfill(3)
cols = ["firm_id", "firm_name", "country", "ghana_link", "sector", "round_type", "amount_reported", "currency", "amount_usd",
        "announced_date", "technology_based_product", "funding_threshold_met", "include_in_analysis_list", "list_source",
        "list_source_url", "source_type", "source_check", "verified_by_second_read", "disrupt_africa_headline_match",
        "coding_basis", "coder", "date_coded", "notes"]
g[cols].sort_values(["announced_date", "firm_name"]).to_csv(os.path.join(ROOT, "coded", "F_firms_ghana.csv"), index=False)

# ---- summary -------------------------------------------------------------------
gi = g[g.include_in_analysis_list.eq("yes")]
aw = h[h.in_africa_window]
summ = {
    "ghana_rows": len(g), "ghana_rows_in_analysis_list": len(gi), "ghana_firms_in_analysis_list": gi.firm_id.nunique(),
    "ghana_rows_verified_by_second_read": int(g.verified_by_second_read.eq("yes").sum()),
    "africa_rounds": len(africa), "africa_firms": africa.firm_id.nunique(),
    "africa_rounds_tech_yes": int(africa.technology_based_product.eq("yes").sum()),
    "africa_window_candidates": len(aw),
    "africa_window_excluded_undisclosed": int(aw.decision.str.contains("not disclosed").sum()),
    "africa_window_excluded_below_1m": int(aw.decision.str.contains("below US").sum()),
    "africa_window_excluded_other": int((aw.decision.str.startswith("exclude") & ~aw.decision.str.contains("not disclosed|below US")).sum()),
}
for y in ["2023", "2024"]:
    summ[f"africa_rounds_{y}"] = int(africa.announced_date.str.startswith(y).sum())
s = pd.Series(summ)
s.to_csv(os.path.join(ROOT, "outputs", "tables", "f_startup_list_summary.csv"), header=["value"])
print(s.to_string())
print(africa.country.value_counts().to_string())
