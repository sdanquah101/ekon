"""Workstream A steps 4-7 and Workstream B steps 1-3: build the analysis file.

Output: clean/authorships.parquet, one row per author per paper per study country.
No names are kept in this file (only the OpenAlex author ID).

Usage: python -I scripts/05_build_analysis_file.py
"""
import glob
import math
import os
import re

import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OA = os.path.join(ROOT, "raw", "openalex")
CLEAN = os.path.join(ROOT, "clean")
COUNTRIES = os.environ.get("STUDY_COUNTRIES", "GH,NG,KE,RW,ZA,PT,CL").split(",")
AFRICA = {"GH", "NG", "KE", "RW", "ZA"}
YEARS = list(range(2010, 2026))
MAX_TEAM = 100  # OpenAlex lists at most 100 authors per work in list results

FIELD_GROUP = {
    17: "Computer science",
    15: "Engineering", 21: "Engineering", 22: "Engineering", 25: "Engineering",
    16: "Physical sciences", 19: "Physical sciences", 23: "Physical sciences",
    26: "Physical sciences", 31: "Physical sciences",
    11: "Life sciences", 13: "Life sciences", 24: "Life sciences",
    28: "Life sciences", 30: "Life sciences",
}


def load_country(cc):
    ydir = os.path.join(OA, f"{cc}_years")
    yfiles = sorted(glob.glob(os.path.join(ydir, "*.parquet")))
    if len(yfiles) == len(YEARS):
        return pd.concat([pd.read_parquet(f) for f in yfiles], ignore_index=True)
    f = os.path.join(OA, f"{cc}.parquet")
    if os.path.exists(f):
        return pd.read_parquet(f)
    raise FileNotFoundError(f"{cc}: extraction incomplete ({len(yfiles)} year files)")


def venue_key(s):
    s = str(s).lower().replace("&", "and")
    s = re.sub(r"\(.*?\)", " ", s)
    s = re.sub(r"[^a-z0-9 ]", " ", s)
    return re.sub(r"^the ", "", re.sub(r"\s+", " ", s).strip())


def main():
    lookup = pd.read_parquet(os.path.join(CLEAN, "gender_lookup.parquet"))
    lookup = lookup.drop_duplicates(["given", "code"]).set_index(["given", "code"])
    venues = pd.read_csv(os.path.join(CLEAN, "leading_venues.csv"))
    ni_keys = set(venues.loc[venues.list == "Nature Index", "venue_key"])
    core = venues[venues.list == "CORE2023 A*"]
    core_keys = set(core.venue_key)
    core_acr = set(core.acronym.str.lower())

    out = []
    for cc in COUNTRIES:
        d = load_country(cc)
        d["country"] = cc
        out.append(d)
    d = pd.concat(out, ignore_index=True)
    d["n_rows_raw"] = 1
    n0 = d.groupby("country").work_id.nunique()

    # --- exclusions -------------------------------------------------------
    d = d[d.team_size < MAX_TEAM].copy()
    d = d[d.year.between(2010, 2025)]

    # --- field groups and alphabetical-order check (A4) -------------------
    d["field_group"] = d.field_id.map(FIELD_GROUP)
    papers = d.drop_duplicates(["country", "work_id"])
    papers = papers[papers.team_size >= 3].copy()
    # probability that a random author order is alphabetical = 1/n!
    papers["expected"] = 1 / papers.team_size.clip(upper=20).map(math.factorial).astype(float)
    # Conventions differ by country (decision D-007), so the check is run per country x field.
    alpha = papers.groupby(["country", "field"]).agg(papers=("work_id", "size"),
                                                   share_alphabetical=("alpha_order", "mean"),
                                                   expected_if_random=("expected", "mean")).reset_index()
    alpha["excess"] = alpha.share_alphabetical - alpha.expected_if_random
    pooled = papers.groupby("field").apply(lambda x: x.alpha_order.mean() - x.expected.mean())
    # flag when alphabetical lists exceed chance by > 2 points; cells with < 30 papers use the pooled field value
    alpha["alphabetical_field"] = np.where(alpha.papers >= 30, alpha.excess > 0.02,
                                           alpha.field.map(pooled) > 0.02)
    alpha.to_csv(os.path.join(CLEAN, "alphabetical_check.csv"), index=False)
    flagged = set(zip(alpha.loc[alpha.alphabetical_field, "country"], alpha.loc[alpha.alphabetical_field, "field"]))
    d["alpha_field"] = [(c, f) in flagged for c, f in zip(d.country, d.field)]
    d["alpha_paper"] = d.alpha_order & (d.team_size >= 3)
    alpha_fields = sorted(f"{c}:{f}" for c, f in flagged)

    # --- gender (Section 5.2) --------------------------------------------
    ctry = d.author_countries.fillna("").str.split("|")
    d["gcode"] = [cc if cc in c else (c[0] if c and c[0] else "")
                  for cc, c in zip(d.country, ctry)]
    key = pd.MultiIndex.from_arrays([d.given.fillna("").str.lower(), d.gcode])
    m = lookup.reindex(key)
    d["p_female"] = m.p_female.values
    d["gender_src"] = np.where(d.given.isna(), "initials_or_missing", m.src.fillna("none").values)
    for t in (0.80, 0.90, 0.95):
        tag = f"g{int(t * 100)}"
        d[tag] = np.select([d.p_female >= t, (1 - d.p_female) >= t], ["F", "M"], "unknown")
    d["gender"] = d["g90"]

    # --- positions ---------------------------------------------------------
    d["is_first"] = d.position == "first"
    d["is_last"] = (d.position == "last") & (d.team_size >= 2)
    d["multi_author"] = d.team_size >= 2

    # --- frontier definitions (Workstream B) --------------------------------
    p = d.drop_duplicates(["country", "work_id"])[["country", "work_id", "field", "year", "cnp"]].copy()
    p["cnp_rank"] = p.groupby(["country", "field", "year"]).cnp.rank(pct=True)
    p["frontier_score"] = p.cnp_rank > 0.90
    p["cnp_decile"] = np.ceil(p.cnp_rank * 10).clip(1, 10)
    d = d.merge(p[["country", "work_id", "cnp_rank", "frontier_score", "cnp_decile"]],
                on=["country", "work_id"], how="left")
    d["frontier_global"] = d.top10_cit.fillna(False).astype(bool)
    vk = d.source_name.fillna("").map(venue_key)
    d["frontier_venue"] = vk.isin(ni_keys) | vk.isin(core_keys) | (
        d.type.eq("conference-paper") & vk.str.split().apply(lambda w: bool(set(w) & core_acr)))

    # --- career-age proxy: years since first appearance in this country's corpus
    first = d.groupby(["country", "author_id"]).year.transform("min")
    d["career_age_proxy"] = (d.year - first).where(d.author_id.notna())

    # --- AI subfield flag (light version of Workstream D) -----------------------
    d["ai_subfield"] = d.subfield.eq("Artificial Intelligence")

    d["africa"] = d.country.isin(AFRICA)
    keep = ["country", "africa", "work_id", "year", "type", "field_id", "field", "field_group",
            "subfield", "ai_subfield", "source_id", "source_name", "cited_by_count", "cnp",
            "cnp_rank", "cnp_decile", "frontier_score", "frontier_global", "frontier_venue",
            "fwci", "team_size", "multi_author", "alpha_field", "alpha_paper", "single_country", "position",
            "is_first", "is_last", "is_corresponding", "author_id", "local", "inst_id",
            "career_age_proxy", "gcode", "p_female", "gender_src", "g80", "g90", "g95", "gender"]
    d[keep].to_parquet(os.path.join(CLEAN, "authorships.parquet"), index=False)

    n1 = d.groupby("country").work_id.nunique()
    summ = pd.DataFrame({"works_extracted": n0, "works_after_exclusions": n1,
                         "author_rows": d.groupby("country").size()})
    summ.to_csv(os.path.join(CLEAN, "sample_summary.csv"))
    print(summ)
    print("alphabetical fields:", sorted(alpha_fields))


if __name__ == "__main__":
    main()
