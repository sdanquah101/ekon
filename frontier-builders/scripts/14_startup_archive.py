"""Workstream F step 1: list Disrupt Africa headlines month by month.

Fetches https://disruptafrica.com/YYYY/MM/ and its /page/N/ pages, one request
every 2 seconds, keeps the raw HTML unchanged in raw/startups/archive/, and
writes clean/startup_headlines.csv (date, title, url). Already-fetched pages
are reused.

Usage: python -I scripts/14_startup_archive.py 2021-01 2026-10 [--cache-only]
"""
import html
import os
import re
import sys
import time

import pandas as pd
import requests

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, "raw", "startups", "archive")
os.makedirs(RAW, exist_ok=True)
DELAY = 5.0  # raised from 2 s after intermittent 403s (D-023)


def months(a, b):
    y, m = map(int, a.split("-"))
    y2, m2 = map(int, b.split("-"))
    while (y, m) <= (y2, m2):
        yield y, m
        m += 1
        if m == 13:
            y, m = y + 1, 1


def get(url, path):
    if os.path.exists(path):
        return open(path, encoding="utf-8", errors="ignore").read()
    for attempt in range(6):
        try:
            r = requests.get(url, timeout=60)
            time.sleep(DELAY)
            if r.status_code == 404:
                return None
            if r.status_code == 200:
                with open(path, "w", encoding="utf-8") as f:
                    f.write(r.text)
                return r.text
            if r.status_code in (403, 429, 503):  # server asks us to slow down: back off
                time.sleep(30 * 2 ** attempt)
        except requests.RequestException:
            time.sleep(DELAY * 3)
    raise RuntimeError(f"failed {url}")


CACHE_ONLY = "--cache-only" in sys.argv
args = [a for a in sys.argv[1:] if not a.startswith("--")]
rows = []
for y, m in months(args[0], args[1]):
    page = 1
    while True:
        url = f"https://disruptafrica.com/{y}/{m:02d}/" + (f"page/{page}/" if page > 1 else "")
        path = os.path.join(RAW, f"{y}-{m:02d}-p{page}.html")
        if CACHE_ONLY and not os.path.exists(path):
            break
        t = get(url, path)
        if t is None:
            break
        found = re.findall(r'<h[23][^>]*>\s*<a[^>]+href="(https://disruptafrica\.com/(\d{4})/(\d{2})/(\d{2})/[^"]+)"[^>]*>(.*?)</a>', t, re.S)
        for u, yy, mm, dd, ti in found:
            rows.append({"date": f"{yy}-{mm}-{dd}", "title": html.unescape(re.sub("<[^>]+>", "", ti)).strip(), "url": u})
        if f"/{y}/{m:02d}/page/{page + 1}/" not in t:
            break
        page += 1
    print(f"{y}-{m:02d}: {len(rows)} headlines so far", flush=True)

out = pd.DataFrame(rows).drop_duplicates("url").sort_values("date")
out.to_csv(os.path.join(ROOT, "clean", "startup_headlines.csv"), index=False)
print(len(out), "headlines")
