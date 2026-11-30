"""Check each Ghana candidate row against its cited source page.

Fetches every source URL once (3 s apart, raw HTML kept in
raw/startups/ghana_sources/) and records whether the firm name and the
reported amount appear in the page text. Writes coded/F_ghana_verification.csv.

Usage: python -I scripts/16_verify_ghana_sources.py
"""
import hashlib
import html
import os
import re
import time

import pandas as pd
import requests

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, "raw", "startups", "ghana_sources")
d = pd.read_csv(os.path.join(ROOT, "coded", "F_ghana_press_candidates.csv"), dtype=str, keep_default_na=False)


def text_of(url):
    fn = os.path.join(RAW, hashlib.sha1(url.encode()).hexdigest()[:16] + ".html")
    if not os.path.exists(fn):
        try:
            r = requests.get(url, timeout=60)
            time.sleep(3)
            if r.status_code != 200:
                return None, r.status_code
            open(fn, "w", encoding="utf-8").write(r.text)
        except requests.RequestException as e:
            return None, str(e)[:40]
    t = open(fn, encoding="utf-8", errors="ignore").read()
    t = re.sub(r"<script.*?</script>|<style.*?</style>", " ", t, flags=re.S)
    return html.unescape(re.sub(r"<[^>]+>", " ", t)), 200


def amount_forms(a):
    a = a.replace(",", "").strip()
    try:
        v = float(a)
    except ValueError:
        return [a]
    forms = {f"{v:,.0f}", f"{v:.0f}"}
    for div, sufs in [(1e6, ["m", " million", "M", "million"]), (1e3, ["k", ",000", " thousand", "K"])]:
        if v >= div:
            x = v / div
            for s in (f"{x:g}", f"{x:.1f}", f"{x:.2f}".rstrip("0").rstrip(".")):
                for suf in sufs:
                    forms.add(s + suf)
    return list(forms)


rows = []
for _, r in d.iterrows():
    t, status = text_of(r.source_url)
    name_ok = amt_ok = None
    if t:
        tt = re.sub(r"\s+", " ", t)
        name_ok = r.firm_name.split(" (")[0].lower() in tt.lower()
        amt_ok = any(f.lower() in tt.lower().replace("us$", "$") for f in amount_forms(r.amount_reported))
    rows.append({"firm_name": r.firm_name, "announced_date": r.announced_date, "amount_reported": r.amount_reported,
                 "source_url": r.source_url, "http": status, "firm_name_found": name_ok, "amount_found": amt_ok})
out = pd.DataFrame(rows)
out.to_csv(os.path.join(ROOT, "coded", "F_ghana_verification.csv"), index=False)
print(out.http.value_counts().to_string())
print("name found:", out.firm_name_found.value_counts().to_dict(), " amount found:", out.amount_found.value_counts().to_dict())
