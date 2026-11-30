"""Section 8 analysis plan for the open-data workstreams (Q1, Q2, Q4) plus the
robustness checks. Reads clean/authorships.parquet and clean/baselines.csv;
writes tables to outputs/tables and figures to outputs/figures.

Gender is inferred from first names and binary. It records how a name is usually
gendered, not how a person identifies. Initials-only names are excluded.

Usage: python -I scripts/06_analysis.py
"""
import os
import warnings

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from scipy import stats

warnings.filterwarnings("ignore")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CLEAN = os.path.join(ROOT, "clean")
TAB = os.path.join(ROOT, "outputs", "tables")
os.makedirs(TAB, exist_ok=True)

COUNTRIES = os.environ.get("STUDY_COUNTRIES", "GH,NG,KE,RW,ZA,PT,CL").split(",")
GROUPS = ["Computer science", "Engineering", "Physical sciences", "Life sciences"]
MIN_N = 30


def wilson(k, n, z=1.96):
    n = np.asarray(n, float)
    k = np.asarray(k, float)
    with np.errstate(invalid="ignore", divide="ignore"):
        p = k / n
        den = 1 + z ** 2 / n
        c = (p + z ** 2 / (2 * n)) / den
        h = z * np.sqrt(p * (1 - p) / n + z ** 2 / (4 * n ** 2)) / den
    return p, c - h, c + h


def share(df, gcol="gender"):
    """Women's share among authors with a known gender, plus bounds."""
    n_f = (df[gcol] == "F").sum()
    n_m = (df[gcol] == "M").sum()
    n_u = (df[gcol] == "unknown").sum()
    n = n_f + n_m
    p, lo, hi = wilson(n_f, n)
    tot = n + n_u
    return pd.Series({
        "n_known": int(n), "n_women": int(n_f), "n_unknown": int(n_u),
        "share_women": p, "ci_low": lo, "ci_high": hi,
        "bound_unknown_as_men": n_f / tot if tot else np.nan,
        "bound_unknown_as_women": (n_f + n_u) / tot if tot else np.nan,
        "small_cell": n < MIN_N,
    })


def steps(d):
    """Rows for each step of the gradient. Position steps drop alphabetical fields."""
    pos = d[~d.alpha_field]
    return {
        "1 all authors": d,
        "2 first authors": pos[pos.is_first],
        "3 last (senior) authors": pos[pos.is_last],
        "4 corresponding authors": d[d.is_corresponding],
    }


def gradient(d, by, gcol="gender", local_only=False):
    rows = []
    if local_only:
        d = d[d.local]
    for keys, g in d.groupby(by, observed=True):
        keys = keys if isinstance(keys, tuple) else (keys,)
        for step, s in steps(g).items():
            r = share(s, gcol)
            for k, v in zip(by, keys):
                r[k] = v
            r["step"] = step
            rows.append(r)
    out = pd.DataFrame(rows)
    allsh = out[out.step == "1 all authors"].set_index(by).share_women
    out = out.join(allsh.rename("share_all"), on=by)
    out["builder_ratio"] = out.share_women / out.share_all
    return out[by + ["step"] + [c for c in out.columns if c not in by + ["step"]]]


def team_measures(d):
    """Rule 2: any woman on the team, woman in the lead position, all-women teams."""
    t = d[["country", "field_group", "work_id"]].copy()
    t["n"], t["n_f"], t["n_u"] = 1, (d.gender == "F").astype(int), (d.gender == "unknown").astype(int)
    p = t.groupby(["country", "field_group", "work_id"], observed=True)[["n", "n_f", "n_u"]].sum()
    lead = d[d.is_first & ~d.alpha_field].set_index(["country", "field_group", "work_id"]).gender
    p["lead_gender"] = lead.reindex(p.index)
    p = p.reset_index()
    p = p[p.n >= 2]
    rows = []
    for (cc, fg), g in p.groupby(["country", "field_group"]):
        known = g[g.n_u == 0]
        lk = g[g.lead_gender.isin(["F", "M"])]
        rows.append({
            "country": cc, "field_group": fg, "papers_multi_author": len(g),
            "share_any_woman_all_known": (known.n_f > 0).mean() if len(known) else np.nan,
            "share_woman_lead": (lk.lead_gender == "F").mean() if len(lk) else np.nan,
            "share_all_women_all_known": (known.n_f == known.n).mean() if len(known) else np.nan,
            "papers_all_known": len(known),
        })
    return pd.DataFrame(rows)


def lead_logit(d, frontier=None, outcome="is_first"):
    """Logit of holding the first-author position. Multi-author papers, non-alphabetical
    fields, known gender. Controls: field, year, log team size, career-age proxy,
    institution (top 30 in the country, rest pooled). SEs clustered by paper."""
    s = d[d.multi_author & ~d.alpha_field & d.gender.isin(["F", "M"])].copy()
    if len(s) < 500:
        return None
    s["female"] = (s.gender == "F").astype(int)
    s["lead"] = s[outcome].astype(int)
    top = s.inst_id.value_counts().index[:30]
    s["inst"] = np.where(s.inst_id.isin(top), s.inst_id, "other")
    s["career"] = s.career_age_proxy.fillna(0)
    s["log_team"] = np.log(s.team_size)
    s["frontier"] = s[frontier].astype(int) if frontier else 0
    if len(s) > 400_000:  # keep run time manageable; papers sampled whole
        w = s.work_id.drop_duplicates().sample(frac=400_000 / len(s), random_state=1)
        s = s[s.work_id.isin(w)]
    f = "lead ~ female + C(field) + C(year) + log_team + career + C(inst)"
    if frontier:
        f += " + frontier + female:frontier"
    m = smf.logit(f, data=s).fit(disp=0, maxiter=200, cov_type="cluster",
                                 cov_kwds={"groups": pd.factorize(s.work_id)[0]})
    out = {"n_rows": len(s), "n_papers": s.work_id.nunique()}
    for term in ["female", "frontier", "female:frontier"]:
        if term in m.params:
            b, se = m.params[term], m.bse[term]
            out.update({f"{term}_OR": np.exp(b), f"{term}_OR_low": np.exp(b - 1.96 * se),
                        f"{term}_OR_high": np.exp(b + 1.96 * se), f"{term}_p": m.pvalues[term]})
    return out


def main():
    d = pd.read_parquet(os.path.join(CLEAN, "authorships.parquet"))
    d["country"] = pd.Categorical(d.country, COUNTRIES)
    d["field_group"] = pd.Categorical(d.field_group, GROUPS)

    # ---- 5.2 coverage --------------------------------------------------------
    cov = d.groupby(["country", "local"], observed=True).agg(
        author_rows=("gender", "size"),
        share_unknown=("gender", lambda s: (s == "unknown").mean()),
        share_initials_or_missing=("gender_src", lambda s: (s == "initials_or_missing").mean()))
    src = pd.crosstab([d.country, d.local], d.gender_src, normalize="index").add_prefix("src_")
    cov = cov.join(src).reset_index()
    cov["flag_over_20pct_unknown"] = cov.share_unknown > 0.20
    cov.to_csv(os.path.join(TAB, "gender_coverage.csv"), index=False)

    # ---- Q1 gradient ------------------------------------------------------
    gradient(d, ["country"]).to_csv(os.path.join(TAB, "q1_gradient_country.csv"), index=False)
    gradient(d, ["country", "field_group"]).to_csv(os.path.join(TAB, "q1_gradient_country_field.csv"), index=False)
    gradient(d, ["country", "field_group"], local_only=True).to_csv(
        os.path.join(TAB, "q1_gradient_country_field_local.csv"), index=False)
    gradient(d, ["country", "field"]).to_csv(os.path.join(TAB, "q1_gradient_country_subjectfield.csv"), index=False)
    gradient(d, ["country", "year"]).to_csv(os.path.join(TAB, "q1_gradient_country_year.csv"), index=False)
    gradient(d, ["country", "field_group", "year"]).to_csv(
        os.path.join(TAB, "q1_gradient_country_field_year.csv"), index=False)
    team_measures(d).to_csv(os.path.join(TAB, "q1_team_measures.csv"), index=False)

    # foreign-led share of first authorships (why the local-only variant matters)
    fa = d[d.is_first & ~d.alpha_field].groupby(["country", "field_group"], observed=True).agg(
        first_authorships=("local", "size"), share_first_author_local=("local", "mean"),
        share_papers_single_country=("single_country", "mean")).reset_index()
    fa.to_csv(os.path.join(TAB, "q1_local_first_authorship.csv"), index=False)

    # ---- Q1 / Q2 logistic regressions ---------------------------------------
    rows = []
    for cc in COUNTRIES + ["AFRICA5"]:
        s = d[d.africa] if cc == "AFRICA5" else d[d.country == cc]
        for spec, fr, oc in [("Q1 adjusted gap, first author", None, "is_first"),
                             ("Q1 adjusted gap, last author", None, "is_last"),
                             ("Q2 frontier (score) x female, first author", "frontier_score", "is_first"),
                             ("Q2 frontier (score) x female, last author", "frontier_score", "is_last"),
                             ("Q2 frontier (venue) x female, first author", "frontier_venue", "is_first"),
                             ("Q2 frontier (venue) x female, last author", "frontier_venue", "is_last")]:
            try:
                r = lead_logit(s, fr, oc)
            except Exception as e:  # report, do not hide
                r = {"error": str(e)[:200]}
            if r:
                r.update({"country": cc, "model": spec})
                rows.append(r)
        print("logit done", cc, flush=True)
    pd.DataFrame(rows).to_csv(os.path.join(TAB, "q1_q2_logit_lead.csv"), index=False)

    # ---- Q2 inside vs outside the frontier -----------------------------------
    rows = []
    for fdef in ["frontier_score", "frontier_global", "frontier_venue"]:
        for (cc, fg, fr), g in d.groupby(["country", "field_group", fdef], observed=True):
            for step, s in steps(g).items():
                r = share(s).to_dict()
                r.update({"country": cc, "field_group": fg, "frontier_definition": fdef,
                          "frontier": bool(fr), "step": step})
                rows.append(r)
    q2 = pd.DataFrame(rows)
    allsh = q2[q2.step == "1 all authors"].set_index(
        ["country", "field_group", "frontier_definition", "frontier"]).share_women
    q2 = q2.join(allsh.rename("share_all"), on=["country", "field_group", "frontier_definition", "frontier"])
    q2["builder_ratio"] = q2.share_women / q2.share_all
    q2.to_csv(os.path.join(TAB, "q2_frontier_inside_outside.csv"), index=False)

    # pooled over field groups, per country
    rows = []
    for fdef in ["frontier_score", "frontier_global", "frontier_venue"]:
        for (cc, fr), g in d.groupby(["country", fdef], observed=True):
            for step, s in steps(g).items():
                r = share(s).to_dict()
                r.update({"country": cc, "frontier_definition": fdef, "frontier": bool(fr), "step": step})
                rows.append(r)
    pd.DataFrame(rows).to_csv(os.path.join(TAB, "q2_frontier_country.csv"), index=False)

    # deciles of within-field-year citation percentile
    rows = []
    pos = d[~d.alpha_field & d.multi_author]
    for (cc, dec), g in pos.groupby(["country", "cnp_decile"], observed=True):
        for step in ["first", "last"]:
            s = g[g.is_first] if step == "first" else g[g.is_last]
            r = share(s).to_dict()
            r.update({"country": cc, "decile": int(dec), "step": f"{step} authors"})
            rows.append(r)
        r = share(g).to_dict()
        r.update({"country": cc, "decile": int(dec), "step": "all authors"})
        rows.append(r)
    pd.DataFrame(rows).to_csv(os.path.join(TAB, "q2_deciles.csv"), index=False)

    # ---- Workstream D (light): AI subfield vs rest of computer science ---------
    cs = d[d.field_group == "Computer science"].copy()
    cs["area"] = np.where(cs.ai_subfield, "Artificial intelligence", "Other computer science")
    gradient(cs, ["country", "area"]).to_csv(os.path.join(TAB, "d_ai_vs_cs.csv"), index=False)
    gradient(cs, ["country", "area"], local_only=True).to_csv(os.path.join(TAB, "d_ai_vs_cs_local.csv"), index=False)

    # ---- Robustness ----------------------------------------------------------
    rows = []
    for gcol in ["g80", "g90", "g95"]:
        g = gradient(d, ["country"], gcol=gcol)
        g["threshold"] = gcol
        rows.append(g)
    pd.concat(rows).to_csv(os.path.join(TAB, "rob_thresholds.csv"), index=False)
    gradient(d, ["country"], local_only=True).to_csv(os.path.join(TAB, "rob_local_only_country.csv"), index=False)
    # alternative alphabetical rule: drop alphabetical papers, keep every field
    alt = d.copy()
    alt["alpha_field"] = alt.alpha_paper
    gradient(alt, ["country"]).to_csv(os.path.join(TAB, "rob_alpha_paper_rule_country.csv"), index=False)
    gradient(alt, ["country", "field_group"]).to_csv(
        os.path.join(TAB, "rob_alpha_paper_rule_country_field.csv"), index=False)
    del alt
    # bounds on Q1 with all unknowns as women / as men are in every gradient table
    # strict gender rule: only country-specific WGND matches
    strict = d.copy()
    strict.loc[strict.gender_src != "code", "gender"] = "unknown"
    gradient(strict, ["country"]).to_csv(os.path.join(TAB, "rob_country_specific_names_only.csv"), index=False)

    # ---- Q4 participation vs builder share -------------------------------------
    q4(d)
    print("analysis done")


def q4(d):
    base = pd.read_csv(os.path.join(CLEAN, "baselines.csv"))
    # builder share = women's share of first authors (local authors, non-alphabetical fields)
    loc = d[d.local]
    rows = []
    for (cc, yr), g in loc.groupby(["country", "year"], observed=True):
        st = steps(g)
        a, f, l = share(st["1 all authors"]), share(st["2 first authors"]), share(st["3 last (senior) authors"])
        rows.append({"country": cc, "year": yr, "share_all_local": a.share_women,
                     "share_first_local": f.share_women, "share_last_local": l.share_women,
                     "n_first": f.n_known})
    cy = pd.DataFrame(rows)
    for ind in ["FRESP.THC", "FGP.5T8.F500600700"]:
        b = base[base.indicator == ind][["country", "year", "value"]].rename(columns={"value": ind})
        cy = cy.merge(b, on=["country", "year"], how="left")
    cy.to_csv(os.path.join(TAB, "q4_country_year_panel.csv"), index=False)

    res = []

    def corr(x, y, label, data):
        s = data[[x, y]].dropna()
        if len(s) < 4:
            res.append({"analysis": label, "x": x, "y": y, "n": len(s)})
            return
        pr = stats.pearsonr(s[x], s[y])
        sr = stats.spearmanr(s[x], s[y])
        sl = stats.linregress(s[x], s[y])
        res.append({"analysis": label, "x": x, "y": y, "n": len(s), "pearson_r": pr[0],
                    "pearson_p": pr[1], "spearman_rho": sr[0], "spearman_p": sr[1],
                    "slope": sl.slope, "slope_se": sl.stderr})

    # (a) country level: latest UIS value vs pooled 2015-2025 builder share
    rec = cy[cy.year >= 2015]
    cl = rec.groupby("country", observed=True)[["share_all_local", "share_first_local", "share_last_local"]].mean()
    for ind in ["FRESP.THC", "FGP.5T8.F500600700"]:
        b = d_latest(base, ind)
        cl = cl.join(b.rename(ind))
    cl.reset_index().to_csv(os.path.join(TAB, "q4_country_level.csv"), index=False)
    for ind in ["FRESP.THC", "FGP.5T8.F500600700", "share_all_local"]:
        for y in ["share_first_local", "share_last_local"]:
            corr(ind, y, "country level (7 countries, 2015-2025 pooled)", cl.reset_index())

    # (b) country x subject field cells: participation in publishing vs builder share
    rows = []
    for (cc, fld), g in loc[loc.year >= 2015].groupby(["country", "field"], observed=True):
        if g.alpha_field.any():
            continue
        st = steps(g)
        a, f, l = share(st["1 all authors"]), share(st["2 first authors"]), share(st["3 last (senior) authors"])
        if f.n_known >= MIN_N and l.n_known >= MIN_N:
            rows.append({"country": cc, "field": fld, "share_all": a.share_women,
                         "share_first": f.share_women, "share_last": l.share_women,
                         "n_first": f.n_known})
    cf = pd.DataFrame(rows)
    cf.to_csv(os.path.join(TAB, "q4_country_field_cells.csv"), index=False)
    corr("share_all", "share_first", "country x field cells (2015-2025, local authors)", cf)
    corr("share_all", "share_last", "country x field cells (2015-2025, local authors)", cf)

    # (c) panel with country and year fixed effects
    fe = []
    for x, y in [("FRESP.THC", "share_first_local"), ("share_all_local", "share_first_local"),
                 ("share_all_local", "share_last_local")]:
        s = cy[[x, y, "country", "year"]].dropna().copy()
        s["xx"], s["yy"] = s[x] * (100 if s[x].max() <= 1 else 1), s[y] * 100
        if len(s) >= 10 and s.country.nunique() >= 2:
            m = smf.ols("yy ~ xx + C(country) + C(year)", data=s).fit(
                cov_type="cluster", cov_kwds={"groups": pd.factorize(s.country)[0]})
            fe.append({"x": x, "y": y, "n": len(s), "countries": s.country.nunique(),
                       "coef_pp_per_pp": m.params["xx"], "se_cluster_country": m.bse["xx"],
                       "p": m.pvalues["xx"]})
    pd.DataFrame(fe).to_csv(os.path.join(TAB, "q4_panel_fe.csv"), index=False)
    pd.DataFrame(res).to_csv(os.path.join(TAB, "q4_correlations.csv"), index=False)

    # (d) decomposition of change in first-author share: numbers vs access
    #     S_first = S_all * R  ->  dS = dS_all * Rbar + S_all_bar * dR
    rows = []
    for cc, g in cy.groupby("country", observed=True):
        e, l_ = g[g.year.between(2010, 2012)], g[g.year.between(2023, 2025)]
        if e.empty or l_.empty:
            continue
        a0, a1 = e.share_all_local.mean(), l_.share_all_local.mean()
        f0, f1 = e.share_first_local.mean(), l_.share_first_local.mean()
        r0, r1 = f0 / a0, f1 / a1
        rows.append({"country": cc, "share_all_2010_12": a0, "share_all_2023_25": a1,
                     "share_first_2010_12": f0, "share_first_2023_25": f1,
                     "ratio_2010_12": r0, "ratio_2023_25": r1, "change_first_pp": 100 * (f1 - f0),
                     "from_participation_pp": 100 * (a1 - a0) * (r0 + r1) / 2,
                     "from_access_to_lead_pp": 100 * (r1 - r0) * (a0 + a1) / 2})
    pd.DataFrame(rows).to_csv(os.path.join(TAB, "q4_decomposition.csv"), index=False)


def d_latest(base, ind):
    b = base[(base.indicator == ind) & base.year.between(2010, 2025)].sort_values("year")
    return b.groupby("country").value.last() / 100


if __name__ == "__main__":
    main()
