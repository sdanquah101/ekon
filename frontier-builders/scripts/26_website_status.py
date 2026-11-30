"""STEM firm frame: website liveness check (activity signal for status).

For each distinct website of firms in the curated lists (Ghana + Africa 20k),
makes one GET request to the listed URL (12 s timeout, redirects followed,
first 30 KB read) with the default client identity, and classifies:
  live     final response 2xx/3xx, or any 4xx other than 404/410 (server up, access restricted)
  parked   page text shows a parked, for-sale, expired or suspended domain
  dead     DNS failure, refused or reset connection, timeout, or 404/410/5xx at the root
           (a TLS failure on https:// is retried once at the http:// address; certificate checks are never disabled)
  social   the listed "website" is a social-media, messaging or link-in-bio page (not checked)
Writes clean/website_status.parquet (website, web_status, http_code, final_url, error, web_checked).

Usage: python -I scripts/26_website_status.py
"""
import concurrent.futures as cf
import datetime as dt
import os
import re

import pandas as pd
import requests

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TODAY = dt.date.today().isoformat()
SOCIAL = re.compile(r"(facebook\.com|fb\.me|instagram\.com|linkedin\.com|twitter\.com|x\.com|wa\.me|whatsapp\.com|linktr\.ee|"
                    r"tiktok\.com|youtube\.com|t\.me|google\.com/maps|goo\.gl|business\.site|g\.page)", re.I)
PARKED = re.compile(r"domain (?:is )?for sale|buy this domain|this domain may be for sale|parkingcrew|sedoparking|"
                    r"domain has expired|domain name has expired|account suspended|this account has been suspended|"
                    r"hugedomains|dan\.com|afternic|parked free|is parked|website is under construction and will be|"
                    r"renew (?:your|this) domain", re.I)

f = pd.read_parquet(os.path.join(ROOT, "clean", "stem_firm_frame.parquet"))
urls = f[(f.in_africa_20k | f.country.eq("GH")) & f.website.notna()].website.str.strip().unique().tolist()
done = set()
OUT = os.path.join(ROOT, "clean", "website_status.parquet")
prev = pd.read_parquet(OUT) if os.path.exists(OUT) else pd.DataFrame()
if len(prev):
    done = set(prev.website)
todo = [u for u in urls if u not in done]
print(len(urls), "websites;", len(todo), "to check", flush=True)


def fetch(url, rec):
    with requests.get(url, timeout=12, allow_redirects=True, stream=True) as r:
        body = r.raw.read(30000, decode_content=True).decode("utf-8", "ignore") if r.raw else ""
        rec.update(http_code=r.status_code, final_url=r.url[:300])
        if PARKED.search(body) or PARKED.search(r.url):
            return {**rec, "web_status": "parked"}
        if r.status_code < 400 or (r.status_code < 500 and r.status_code not in (404, 410)):
            return {**rec, "web_status": "live"}
        return {**rec, "web_status": "dead"}


def check(u):
    rec = {"website": u, "web_checked": TODAY, "http_code": None, "final_url": None, "error": None}
    if SOCIAL.search(u):
        return {**rec, "web_status": "social"}
    url = u if re.match(r"^https?://", u, re.I) else "http://" + u
    try:
        return fetch(url, rec)
    except requests.exceptions.SSLError:
        try:
            return {**fetch(re.sub(r"^https://", "http://", url, flags=re.I), rec), "error": "SSLError (http retry)"}
        except requests.RequestException as e:
            return {**rec, "web_status": "dead", "error": "SSLError; http: " + type(e).__name__}
    except requests.RequestException as e:
        return {**rec, "web_status": "dead", "error": type(e).__name__}
    except Exception as e:  # malformed URL etc.
        return {**rec, "web_status": "dead", "error": type(e).__name__}


res = []
with cf.ThreadPoolExecutor(max_workers=48) as ex:
    for i, r in enumerate(ex.map(check, todo)):
        res.append(r)
        if i % 1000 == 0:
            print(i, flush=True)
            pd.concat([prev, pd.DataFrame(res)]).to_parquet(OUT, index=False)
out = pd.concat([prev, pd.DataFrame(res)], ignore_index=True).drop_duplicates("website", keep="last")
out.to_parquet(OUT, index=False)
print(out.web_status.value_counts().to_string())
print(out.error.value_counts().head(8).to_string())
