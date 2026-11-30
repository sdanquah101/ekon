"""Workstream A, steps 1-3 and 5: extract works and authorships from OpenAlex.

One run per country. Writes one row per author per paper to
raw/openalex/<CC>.parquet. Only the first given-name token is kept (for gender
assignment); full names are not stored. Surnames are used in memory only to
flag papers whose author list is alphabetical (Workstream A step 4).

Usage: python -I scripts/01_extract_openalex.py GH [year ...]
"""
import json
import os
import sys
import time
import unicodedata
from datetime import datetime, timezone

import pandas as pd
import requests

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "raw", "openalex")
os.makedirs(OUT, exist_ok=True)

YEARS = "2010-2025"
Y0, Y1 = 2010, 2025
TYPES = "article|conference-paper"
# Physical Sciences domain (incl. engineering and computer science) + Life Sciences domain
FIELDS = [15, 16, 17, 19, 21, 22, 23, 25, 26, 31, 11, 13, 24, 28, 30]
SELECT = ",".join([
    "id", "publication_year", "type", "primary_topic", "primary_location",
    "authorships", "cited_by_count", "citation_normalized_percentile", "fwci",
])


def strip_accents(s):
    return "".join(c for c in unicodedata.normalize("NFKD", s) if not unicodedata.combining(c))


def first_given(name):
    """First given-name token, lower-case. None for initials-only names."""
    if not name:
        return None
    toks = name.replace(",", " ").split()
    if not toks:
        return None
    t = toks[0].strip(".-'")
    if len(t) <= 1 or "." in toks[0] and len(t) <= 2:
        return None
    # hyphenated first names: keep the first part
    t = t.split("-")[0]
    if len(t) <= 1:
        return None
    return t.lower()


def surname(name):
    toks = (name or "").split()
    return strip_accents(toks[-1]).lower() if toks else ""


def fetch(url, params):
    r = None
    for attempt in range(8):
        try:
            r = requests.get(url, params=params, timeout=120)
            if r.status_code == 200:
                return r.json()
            if r.status_code not in (429, 500, 502, 503, 504):
                break
        except requests.RequestException:
            pass
        time.sleep(min(2 ** attempt, 60))
    raise RuntimeError(f"request failed ({getattr(r, 'status_code', None)}): {params}: {getattr(r, 'text', '')[:300]}")


def work_rows(w, cc):
    out = []
    auths = w.get("authorships") or []
    n = len(auths)
    pt = w.get("primary_topic") or {}
    field = (pt.get("field") or {})
    sub = (pt.get("subfield") or {})
    loc = w.get("primary_location") or {}
    src = (loc.get("source") or {}) if loc else {}
    cnp = w.get("citation_normalized_percentile") or {}
    all_countries = set()
    for a in auths:
        all_countries.update(a.get("countries") or [])
    sn = [surname((a.get("author") or {}).get("display_name")) for a in auths]
    alpha = n >= 3 and sn == sorted(sn)
    for a in auths:
        au = a.get("author") or {}
        ctry = a.get("countries") or []
        insts = a.get("institutions") or []
        out.append({
            "work_id": w["id"].rsplit("/", 1)[-1],
            "year": w.get("publication_year"),
            "type": (w.get("type") or ""),
            "field_id": int(str(field.get("id", "0")).rsplit("/", 1)[-1] or 0),
            "field": field.get("display_name"),
            "subfield": sub.get("display_name"),
            "source_id": (src.get("id") or "").rsplit("/", 1)[-1] or None,
            "source_name": src.get("display_name"),
            "cited_by_count": w.get("cited_by_count"),
            "cnp": cnp.get("value"),
            "top10_cit": cnp.get("is_in_top_10_percent"),
            "fwci": w.get("fwci"),
            "team_size": n,
            "alpha_order": alpha,
            "single_country": all_countries == {cc},
            "position": a.get("author_position"),
            "is_corresponding": bool(a.get("is_corresponding")),
            "author_id": (au.get("id") or "").rsplit("/", 1)[-1] or None,
            "given": first_given(au.get("display_name") or a.get("raw_author_name")),
            "author_countries": "|".join(ctry),
            "local": cc in ctry,
            "inst_id": (insts[0].get("id") or "").rsplit("/", 1)[-1] if insts else None,
        })
    return out


def main(cc, only_years=None):
    cc = cc.upper()
    base = (f"authorships.institutions.country_code:{cc},"
            f"type:{TYPES},is_retracted:false")
    flt = base + f",publication_year:{YEARS},primary_topic.field.id:{'|'.join(str(f) for f in FIELDS)}"
    url = "https://api.openalex.org/works"
    rows = []
    n_works = 0
    started = datetime.now(timezone.utc).isoformat()
    total = 0
    # Without an API key OpenAlex serves only the first 10,000 results of a query
    # (page paging; cursor paging needs a key). Slice by year x field so that
    # every slice is below that limit.
    ckdir = os.path.join(OUT, f"{cc}_years")
    os.makedirs(ckdir, exist_ok=True)
    for year in (only_years or range(Y0, Y1 + 1)):
        ck = os.path.join(ckdir, f"{year}.parquet")
        if os.path.exists(ck):  # checkpoint from an earlier run
            yd = pd.read_parquet(ck)
            rows.append(yd)
            n_works += yd.work_id.nunique()
            total += int(yd.attrs.get("count", 0)) if hasattr(yd, "attrs") else 0
            continue
        yrows = []
        for fid in FIELDS:
            sflt = base + f",publication_year:{year},primary_topic.field.id:{fid}"
            page = 1
            while True:
                params = {"filter": sflt, "per-page": 200, "page": page, "select": SELECT}
                d = fetch(url, params)
                if page == 1:
                    total += d["meta"]["count"]
                    if d["meta"]["count"] > 10000:
                        raise RuntimeError(f"slice over 10,000: {sflt}")
                res = d["results"]
                for w in res:
                    n_works += 1
                    yrows.extend(work_rows(w, cc))
                if len(res) < 200:
                    break
                page += 1
        yd = pd.DataFrame(yrows)
        yd.to_parquet(ck + ".tmp", index=False)
        os.replace(ck + ".tmp", ck)
        rows.append(yd)
        print(f"{cc}: {year} done, {n_works} works so far", flush=True)
    if only_years:
        return  # worker mode: checkpoints only; the full run assembles them
    df = pd.concat(rows, ignore_index=True).drop_duplicates()
    n_works = df.work_id.nunique()
    df.to_parquet(os.path.join(OUT, f"{cc}.parquet"), index=False)
    log = {
        "source": "OpenAlex API (api.openalex.org/works)",
        "country": cc, "filter": flt, "select": SELECT,
        "paging": "page paging within year x field slices (no API key)",
        "started_utc": started, "finished_utc": datetime.now(timezone.utc).isoformat(),
        "works_reported_this_run": total, "works_retrieved": n_works, "author_rows": len(df),
    }
    with open(os.path.join(OUT, f"{cc}_download.json"), "w") as f:
        json.dump(log, f, indent=2)
    print(f"{cc} done: {n_works} works, {len(df)} author rows", flush=True)


if __name__ == "__main__":
    # optional extra args: specific years to fetch (worker mode, checkpoints only)
    main(sys.argv[1], [int(y) for y in sys.argv[2:]] or None)
