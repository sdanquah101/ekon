"""STEM firm frame: GitHub organisations located in the study countries.

Uses the GitHub REST API through the authenticated `gh` CLI:
  * search/users with type:org and location terms per country, split by
    creation year so each query stays under the 1,000-result cap;
  * users/{login} for each organisation's profile (name, blog, description,
    location, public repos, created/updated dates).
Only organisation accounts are collected, not personal accounts.
GitHub's Acceptable Use Policies allow research use of public, non-personal
information if resulting publications are open access (D-031).

Writes raw/github/orgs_<CC>.json and clean/github_orgs.parquet.

Usage: python -I scripts/22_github_orgs.py GH NG KE RW ZA
"""
import json
import os
import subprocess
import sys
import time

import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, "raw", "github")
os.makedirs(RAW, exist_ok=True)
LOC = {
    "GH": ["Ghana", "Accra", "Kumasi", "Tema", "Takoradi", "Tamale"],
    "NG": ["Nigeria", "Lagos", "Abuja", "Ibadan", "Port Harcourt", "Enugu", "Kano"],
    "KE": ["Kenya", "Nairobi", "Mombasa", "Kisumu"],
    "RW": ["Rwanda", "Kigali"],
    "ZA": ["South Africa", "Cape Town", "Johannesburg", "Pretoria", "Durban"],
}
YEARS = [("2008-01-01", "2015-12-31")] + [(f"{y}-01-01", f"{y}-12-31") for y in range(2016, 2027)]


def gh(path, params=None):
    cmd = ["gh", "api", "-X", "GET", path]
    for k, v in (params or {}).items():
        cmd += ["-f", f"{k}={v}"]
    for attempt in range(5):
        p = subprocess.run(cmd, capture_output=True, text=True)
        if p.returncode == 0:
            return json.loads(p.stdout)
        if "rate limit" in p.stderr.lower() or "403" in p.stderr:
            print("  rate limited, waiting 60 s:", p.stderr.strip()[:100], flush=True)
            time.sleep(60)
            continue
        print("  gh error:", p.stderr.strip()[:150], flush=True)
        if "404" in p.stderr:
            return None
        time.sleep(5)
    raise RuntimeError(p.stderr[:200])


def search_country(cc):
    logins = {}
    for loc in LOC[cc]:
        for a, b in YEARS:
            q = f'type:org location:"{loc}" created:{a}..{b}'
            page = 1
            while True:
                r = gh("search/users", {"q": q, "per_page": "100", "page": str(page)})
                print(f"  {q} p{page}: {len(r.get('items', [])) if r else 0} of {r.get('total_count') if r else '?'}", flush=True)
                time.sleep(2.2)  # search API: 30 requests a minute
                items = r.get("items", []) if r else []
                for it in items:
                    logins[it["login"]] = loc
                if len(items) < 100 or page * 100 >= min(r.get("total_count", 0), 1000):
                    if r and r.get("total_count", 0) > 1000:
                        print(f"  warning: {q} has {r['total_count']} results (cap 1000)", flush=True)
                    break
                page += 1
    return logins


rows = []
for cc in sys.argv[1:]:
    fn = os.path.join(RAW, f"orgs_{cc}.json")
    if os.path.exists(fn):
        prof = json.load(open(fn))
    else:
        logins = search_country(cc)
        print(cc, len(logins), "organisations found; fetching profiles", flush=True)
        prof = {}
        for i, (login, loc) in enumerate(logins.items()):
            u = gh(f"users/{login}")
            if u and u.get("type") == "Organization":
                prof[login] = {k: u.get(k) for k in ["login", "name", "blog", "description", "location", "public_repos",
                                                      "created_at", "updated_at", "html_url", "is_verified"]}
                prof[login]["matched_location_term"] = loc
            time.sleep(0.8)
            if i % 200 == 0:
                print(f"  {cc}: {i}/{len(logins)}", flush=True)
        json.dump(prof, open(fn, "w"))
    for p in prof.values():
        rows.append({**p, "country": cc})
    print(cc, len(prof), "organisation profiles", flush=True)
pd.DataFrame(rows).to_parquet(os.path.join(ROOT, "clean", "github_orgs.parquet"), index=False)
