"""STEM firm frame, step 3: merge sources, attach funders and status, curate lists.

Inputs:
  clean/frame_overture.parquet          (21)  Overture STEM firms
  raw/wikidata/*.json                    (20)  Wikidata businesses (STEM-filtered here)
  clean/da_firm_events.parquet           (23)  Disrupt Africa funding and closure events
  coded/F_firms_ghana.csv                (18)  Ghana funded-startup list
  raw/funders/ifc_projects.json                IFC Investment Services Projects (CC BY 4.0)
  clean/website_status.parquet (optional, 25)  website liveness results
Outputs:
  clean/stem_firm_frame.parquet          all firms
  coded/stem_firms_ghana.csv             curated Ghana list
  coded/stem_firms_africa_20k.csv        curated Africa-wide list (20,000)
  outputs/tables/stem_frame_summary.csv

Usage: python -I scripts/24_build_frame.py
"""
import glob
import json
import os
import re
import unicodedata

import pandas as pd
from rapidfuzz import fuzz, process

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
J = lambda *p: os.path.join(ROOT, *p)
TARGET_AFRICA = 20000

ISO = {"Nigeria": "NG", "Kenya": "KE", "South Africa": "ZA", "Egypt": "EG", "Ghana": "GH", "Rwanda": "RW", "Tunisia": "TN",
       "Morocco": "MA", "Uganda": "UG", "Tanzania": "TZ", "Ethiopia": "ET", "Senegal": "SN", "Cote d'Ivoire": "CI",
       "Cameroon": "CM", "Zambia": "ZM", "Zimbabwe": "ZW", "Algeria": "DZ", "Botswana": "BW", "Namibia": "NA", "Malawi": "MW",
       "Mozambique": "MZ", "Benin": "BJ", "Togo": "TG", "DR Congo": "CD", "Sudan": "SD", "Somalia": "SO", "Mauritius": "MU",
       "Madagascar": "MG", "Sierra Leone": "SL", "Liberia": "LR", "Gambia": "GM", "Mali": "ML", "Burkina Faso": "BF",
       "Niger": "NE", "Angola": "AO", "Libya": "LY", "Gabon": "GA", "Burundi": "BI",
       # IFC spellings
       "Egypt, Arab Republic of": "EG", "Cote D'Ivoire": "CI", "Congo, Democratic Republic of": "CD", "Gambia, The": "GM",
       "Congo, Republic of": "CG", "Cabo Verde": "CV", "Eswatini": "SZ", "Lesotho": "LS", "Guinea": "GN", "Chad": "TD",
       "Central African Republic": "CF", "Mauritania": "MR", "Djibouti": "DJ", "Eritrea": "ER", "South Sudan": "SS",
       "Guinea-Bissau": "GW", "Equatorial Guinea": "GQ", "Comoros": "KM", "Seychelles": "SC", "Sao Tome and Principe": "ST"}
LEGAL = re.compile(r"\b(ltd|limited|plc|llc|inc|pty|sarl|sa|sas|gmbh|co|company|group|holdings?|enterprises?|ventures?|"
                   r"technologies|technology|tech|solutions|services|international|africa|ghana|nigeria|kenya)\b\.?", re.I)


def norm(name):
    s = unicodedata.normalize("NFKD", str(name)).encode("ascii", "ignore").decode().lower()
    s = re.sub(r"[^a-z0-9 ]", " ", s)
    core = re.sub(r"\s+", " ", LEGAL.sub(" ", s)).strip()
    return core or re.sub(r"\s+", " ", s).strip()


def clean_firm(n):
    n = re.sub(r"^(?:[A-Z][a-z]+-based|[a-z][\w-]*)\s+", "", str(n).strip())  # "Mauritius-based X", "cybersecurity X"
    return n.strip(" ,")


# ---------------------------------------------------------------- Overture
ov = pd.read_parquet(J("clean", "frame_overture.parquet"))
ov["src_overture"] = True
frame = ov.rename(columns={"name": "firm_name"})
frame["firm_key"] = frame.name_key
frame["sources"] = "overture"

# ---------------------------------------------------------------- other sources -> common rows
extra = []

# Wikidata (STEM-filtered)
WD_STEM = re.compile(r"software|technolog|telecommunic|internet|computer|electronic|engineering|pharmac|biotech|energy|"
                     r"electric power|solar|chemical|aerospace|semiconductor|laborator|mobile phone|e-commerce|fintech|"
                     r"financial technology|startup|information", re.I)
WD_NOT = re.compile(r"school|universit|college|hotel|library|bank\b|church|hospital|museum|stadium|airline|farm\b", re.I)
wd_rows = []
for f in glob.glob(J("raw", "wikidata", "*.json")):
    for x in json.load(open(f)):
        g = lambda k: x.get(k, {}).get("value")
        wd_rows.append({"wikidata_id": g("f").rsplit("/", 1)[-1], "firm_name": g("fLabel"), "industries": g("industries") or "",
                        "instances": g("instances") or "", "inception": g("inception"), "dissolved": g("dissolved"),
                        "website": g("website"), "investors": g("investors"), "owners": g("owners"), "wd_file": os.path.basename(f)})
wd = pd.DataFrame(wd_rows)
wd_cc = {}
if len(wd):
    # country of each file: look it up from the cached country list query results is not stored; use the QID->ISO map below
    QID_ISO = {"Q117": "GH", "Q1033": "NG", "Q114": "KE", "Q1037": "RW", "Q258": "ZA", "Q79": "EG", "Q1028": "MA", "Q948": "TN",
               "Q262": "DZ", "Q1036": "UG", "Q924": "TZ", "Q115": "ET", "Q1041": "SN", "Q1008": "CI", "Q1009": "CM", "Q953": "ZM",
               "Q954": "ZW", "Q963": "BW", "Q1030": "NA", "Q1020": "MW", "Q1029": "MZ", "Q962": "BJ", "Q945": "TG", "Q974": "CD",
               "Q1049": "SD", "Q1045": "SO", "Q1027": "MU", "Q1019": "MG", "Q1044": "SL", "Q1014": "LR", "Q1005": "GM", "Q912": "ML",
               "Q965": "BF", "Q1032": "NE", "Q916": "AO", "Q1016": "LY", "Q1000": "GA", "Q967": "BI", "Q929": "CF", "Q971": "CG",
               "Q977": "DJ", "Q986": "ER", "Q1006": "GN", "Q1007": "GW", "Q983": "GQ", "Q1013": "LS", "Q1025": "MR", "Q1050": "SZ",
               "Q657": "TD", "Q958": "SS", "Q1011": "CV", "Q970": "KM", "Q1042": "SC", "Q1039": "ST"}
    wd["country"] = wd.wd_file.str.replace(".json", "", regex=False).map(QID_ISO)
    wd = wd[wd.country.notna()]
    txt = wd.industries + "|" + wd.instances
    wd = wd[txt.str.contains(WD_STEM) & ~wd.instances.str.contains(WD_NOT) & ~wd.firm_name.str.match(r"^Q\d+$")]
    for _, r in wd.iterrows():
        extra.append({"firm_name": r.firm_name, "country": r.country, "source": "wikidata", "website": r.website,
                      "sector": "per Wikidata: " + (r.industries.split("|")[0] if r.industries else r.instances.split("|")[0]),
                      "wikidata_id": r.wikidata_id, "inception": r.inception, "dissolved": r.dissolved,
                      "funders": "|".join(x for x in [r.investors] if x), "owners": r.owners,
                      "funding_event": bool(r.investors)})

# Disrupt Africa events
da = pd.read_parquet(J("clean", "da_firm_events.parquet"))
da["iso"] = da.country.map(ISO)
FIXES = {"raises after failing to": "Copia"}
da["firm_name"] = da.firm_name.replace(FIXES).map(clean_firm)
da["investors"] = da.investors.str.replace(r"\bPlug\b$", "Plug and Play", regex=True)
da = da[da.iso.notna() & da.firm_name.str.len().gt(1) & ~da.firm_name.str.match(r"^\d+\s")
        & ~da.firm_name.str.contains(r",|\bstartups\b|\bfirms\b", case=False)]  # headline parse errors (D-040)
da["investors"] = da.investors.where(da.investors.notna(), None)
for _, r in da.iterrows():
    extra.append({"firm_name": r.firm_name, "country": r.iso, "source": "disrupt_africa", "sector": "technology startup",
                  "funding_event": r.event == "funding", "closure_event": r.event == "closure",
                  "funders": r.investors if isinstance(r.investors, str) else None, "funding_detail": f"{r.date}: {'$%.0f' % r.amount_usd if pd.notna(r.amount_usd) else 'amount n/a'} "
                  f"({'investors: ' + r.investors if isinstance(r.investors, str) else 'investors not named'}) [{r.url}]",
                  "closure_detail": f"{r.date}: {r.headline} [{r.url}]" if r.event == "closure" else None})

# Ghana funded-startup list
gh = pd.read_csv(J("coded", "F_firms_ghana.csv"), dtype=str, keep_default_na=False)
for _, r in gh.iterrows():
    extra.append({"firm_name": re.sub(r"\s*\(.*?\)", "", r.firm_name), "country": "GH", "source": "ghana_funded_list",
                  "sector": "technology startup" if r.technology_based_product == "yes" else "startup (tech unclear)",
                  "funding_event": True, "funding_detail": f"{r.announced_date}: {r.round_type} {r.amount_reported} {r.currency} [{r.list_source_url}]"})

# Ghana NCA registers (25)
if os.path.exists(J("clean", "ghana_registers.parquet")):
    reg = pd.read_parquet(J("clean", "ghana_registers.parquet"))
    # the 2016-17 value-added list includes any short-code holder (banks, ministries, brands); keep tech-named ones only (D-039)
    VAS_TECH = re.compile(r"tech|telecom|digital|mobile|solution|system|network|data|soft|\bnet|sms|\bict\b|wireless|lab|"
                          r"media|interactive|cloud|comm|infotech|innov|web|app", re.I)
    VAS_NOT = re.compile(r"bank|financ|insur|ministry|foundation|church|assembly|authority|council|lottery|fm\b|radio|tv\b", re.I)
    reg = reg[reg.service.ne("value-added services") | (reg.firm_name.str.contains(VAS_TECH) & ~reg.firm_name.str.contains(VAS_NOT))]
    for _, r in reg.iterrows():
        extra.append({"firm_name": r.firm_name, "country": "GH", "source": "nca_register", "sector": f"telecoms ({r.service})",
                      "register_status": f"{r.status_text} ({r.register})"})

# IFC
ifc = pd.DataFrame(json.load(open(J("raw", "funders", "ifc_projects.json"))))
ifc["iso"] = ifc.country.map(ISO)
ifc = ifc[ifc.iso.notna()]
IFC_STEM = ifc.industry.isin(["Telecommunications and Technology", "Manufacturing", "Infrastructure", "Health, Education and Life Sciences"])
IFC_NOT = re.compile(r"school|universit|college|hospital|clinic|bank|hotel|cement|education|road|port\b|airport|financ|"
                     r"microfin|leasing|insur|development|fund|capital|invest|glass|steel|iron|textile|food|beverage|brew|sugar|"
                     r"flour|packag|paper|plastic", re.I)
MFG_TECH = re.compile(r"pharma|chemi|electr|cable|technolog|engineer|power|energ|solar|telecom|digital|semicond|medic|lab", re.I)
for _, r in ifc.iterrows():
    stem = bool(IFC_STEM.loc[_]) and not IFC_NOT.search(str(r.company_name)) and \
        (r.industry != "Manufacturing" or bool(MFG_TECH.search(str(r.company_name))))
    extra.append({"firm_name": r.company_name, "country": r.iso, "source": "ifc" if stem else "ifc_funder_only",
                  "sector": f"per IFC: {r.industry}", "funding_event": True, "funders": "IFC",
                  "funding_detail": f"{str(r.ifc_approval_date)[:11]}: IFC {r.product_line or ''} "
                                    f"US${r.total_ifc_investment_as_approved_by_boardmillion__usd}m [IFC project {r.project_number}]"})
# Proparco (AFD open data portal)
FR = {"Côte d'Ivoire": "CI", "Kenya": "KE", "Sénégal": "SN", "Nigéria": "NG", "Cameroun": "CM", "Afrique du Sud": "ZA",
      "Tunisie": "TN", "Egypte": "EG", "Égypte": "EG", "Maroc": "MA", "Ghana": "GH", "Madagascar": "MG", "Bénin": "BJ", "Togo": "TG",
      "Burkina Faso": "BF", "Mali": "ML", "Niger": "NE", "Guinée": "GN", "Mauritanie": "MR", "République démocratique du Congo": "CD",
      "RDC": "CD", "Congo": "CG", "Gabon": "GA", "Tanzanie": "TZ", "Ouganda": "UG", "Rwanda": "RW", "Ethiopie": "ET", "Éthiopie": "ET",
      "Zambie": "ZM", "Zimbabwe": "ZW", "Mozambique": "MZ", "Angola": "AO", "Namibie": "NA", "Botswana": "BW", "Malawi": "MW",
      "Maurice": "MU", "Djibouti": "DJ", "Tchad": "TD", "Centrafrique": "CF", "Sierra Leone": "SL", "Liberia": "LR", "Gambie": "GM",
      "Cap-Vert": "CV", "Algérie": "DZ", "Libye": "LY", "Soudan": "SD", "Somalie": "SO", "Comores": "KM", "Seychelles": "SC",
      "Burundi": "BI", "Guinée-Bissau": "GW", "Lesotho": "LS", "Eswatini": "SZ"}
if os.path.exists(J("raw", "funders", "proparco_projects.json")):
    pp = pd.DataFrame(json.load(open(J("raw", "funders", "proparco_projects.json"))))
    pp["iso"] = pp.pays_de_realisation.map(FR)
    pp = pp[pp.iso.notna() & pp.nom_du_client.notna()]
    PP_STEM = re.compile(r"energ|t[ée]l[ée]com|num[ée]rique|digital|industrie|sant[ée]", re.I)
    PP_NOT = re.compile(r"h[oô]pital|clinique|clinic|hospital|[ée]cole|universit|banque|bank|fonds|fund|financ|microfin|"
                        r"development|d[ée]veloppement|leasing|assur|insur|capital|invest", re.I)
    for _, r in pp.iterrows():
        sec = str(r.secteur_s_concerne_s_par_le_projet)
        stem = bool(PP_STEM.search(sec)) and not PP_NOT.search(str(r.nom_du_client)) and \
            ("ndustrie" not in sec or bool(MFG_TECH.search(str(r.nom_du_client))))
        extra.append({"firm_name": r.nom_du_client, "country": r.iso, "source": "proparco" if stem else "proparco_funder_only",
                      "sector": f"per Proparco: {sec}", "funding_event": True, "funders": "Proparco",
                      "funding_detail": f"{r.date_de_signature}: Proparco {r.type_de_financement_1 or ''} "
                                        f"EUR {r.montant_du_financement_en_euro:,.0f} [Proparco {r.id_concours}]"})

ex = pd.DataFrame(extra)
ex["firm_key"] = ex.firm_name.map(norm)
ex = ex[ex.firm_key.str.len() >= 2]

# ---------------------------------------------------------------- match extra rows to Overture firms (within country)
frame = frame.reset_index(drop=True)
frame["firm_id"] = ["F" + str(i).zfill(6) for i in range(len(frame))]
key_index = {cc: (g.firm_key.tolist(), g.firm_id.tolist()) for cc, g in frame.groupby("country")}
new_rows = {}


def match(cc, key):
    keys, ids = key_index.get(cc, ([], []))
    if not keys:
        return None
    m = process.extractOne(key, keys, scorer=fuzz.token_sort_ratio, score_cutoff=92)
    return ids[m[2]] if m else None


ex["firm_id"] = [match(c, k) for c, k in zip(ex.country, ex.firm_key)]
# rows with no Overture match: group by (country, key) into new firms; IFC funder-only rows never create firms
unmatched = ex[ex.firm_id.isna() & ~ex.source.isin(["ifc_funder_only", "proparco_funder_only"])]
for (cc, key), g in unmatched.groupby(["country", "firm_key"]):
    fid = "N" + str(len(new_rows)).zfill(6)
    new_rows[fid] = {"firm_id": fid, "firm_name": g.firm_name.iloc[0], "country": cc, "firm_key": key,
                     "sector": g.sector.iloc[0], "website": g.website.dropna().iloc[0] if "website" in g and g.website.notna().any() else None,
                     "sources": "", "selection_basis": "source list", "src_overture": False}
    ex.loc[g.index, "firm_id"] = fid
frame = pd.concat([frame, pd.DataFrame(new_rows.values())], ignore_index=True)
ex = ex[ex.firm_id.notna()]

# ---------------------------------------------------------------- aggregate evidence per firm
agg = ex.groupby("firm_id").agg(
    extra_sources=("source", lambda s: "|".join(sorted(set(x.replace("_funder_only", "") for x in s)))),
    funders=("funders", lambda s: "|".join(sorted(set("|".join(s.dropna()).split("|")) - {""}))),
    funding_record=("funding_event", lambda s: bool(s.fillna(False).any())),
    funding_details=("funding_detail", lambda s: " ;; ".join(s.dropna().unique()[:8])),
    closure_event=("closure_event", lambda s: bool(s.fillna(False).any())),
    closure_details=("closure_detail", lambda s: " ;; ".join(s.dropna().unique())),
    wikidata_id=("wikidata_id", lambda s: s.dropna().iloc[0] if s.notna().any() else None),
    inception=("inception", lambda s: s.dropna().iloc[0][:10] if s.notna().any() else None),
    dissolved=("dissolved", lambda s: s.dropna().iloc[0][:10] if s.notna().any() else None),
    owners=("owners", lambda s: "|".join(sorted(set("|".join(s.dropna()).split("|")) - {""}))),
    website_extra=("website", lambda s: s.dropna().iloc[0] if s.notna().any() else None),
    register_status=("register_status", lambda s: "; ".join(s.dropna().unique()) if s.notna().any() else None),
).reset_index()
frame = frame.merge(agg, on="firm_id", how="left")
frame["sources"] = (frame.sources.fillna("") + "|" + frame.extra_sources.fillna("")).str.strip("|").str.replace(r"\|+", "|", regex=True)
frame["n_sources"] = frame.sources.str.split("|").map(lambda x: len([y for y in x if y]))
frame["website"] = frame.website.fillna(frame.website_extra)
for c in ["funding_record", "closure_event"]:
    frame[c] = frame[c].fillna(False).astype(bool)

# ---------------------------------------------------------------- status
ws = None
if os.path.exists(J("clean", "website_status.parquet")):
    ws = pd.read_parquet(J("clean", "website_status.parquet")).drop_duplicates("website")
    # a refusal by this session's egress proxy says nothing about the site (D-038)
    ws.loc[ws.error.fillna("").str.contains("ProxyError"), "web_status"] = "unchecked (proxy refused)"
    frame = frame.merge(ws[["website", "web_status", "web_checked"]], on="website", how="left")
else:
    frame["web_status"], frame["web_checked"] = None, None
recent = frame.source_updated.fillna("").str[:4].isin(["2025", "2026"])
all_closed = frame.n_locations.fillna(0).gt(0) & frame.n_closed.fillna(0).eq(frame.n_locations.fillna(-1))
ev = []
status = []
for i, r in frame.iterrows():
    e = []
    if r.closure_event:
        e.append("closure reported (Disrupt Africa)")
    if pd.notna(r.dissolved):
        e.append(f"dissolved {r.dissolved} (Wikidata)")
    if all_closed.loc[i]:
        e.append("all Overture locations permanently closed")
    if e:
        status.append("folded"); ev.append("; ".join(e)); continue
    # Overture's update_time is its processing date, not an observation date (D-034), so it is not used.
    if r.operating_status == "open":
        e.append("Overture source marks it open")
    if isinstance(r.register_status, str) and r.register_status.startswith("Operational"):
        e.append(r.register_status)
    if r.web_status == "live":
        e.append(f"website responds ({r.web_checked})")
    if e:
        status.append("active (evidence)"); ev.append("; ".join(e))
    elif isinstance(r.register_status, str) and r.register_status.startswith("Not Operational"):
        status.append("not operating (regulator)"); ev.append(r.register_status)
    else:
        weak = []
        if r.web_status in ("dead", "parked"):
            weak.append(f"website {r.web_status} ({r.web_checked})")
        status.append("unknown"); ev.append("; ".join(weak) or "no status evidence")
frame["status"], frame["status_evidence"] = status, ev

# ---------------------------------------------------------------- curate
frame["evidence_score"] = (
    2 * (frame.n_sources - 1).clip(lower=0) + (frame.website.notna() & frame.web_status.ne("social")) * 1
    + frame.max_confidence.fillna(0.5)
    + frame.funding_record * 1 + frame.selection_basis.eq("category") * 1 + frame.n_locations.fillna(1).gt(1) * 0.5
    + frame.status.eq("active (evidence)") * 1 - frame.clinical_lab.fillna(False).astype(bool) * 0.5)
frame["non_overture_evidence"] = frame.sources.str.contains("wikidata|disrupt_africa|ghana_funded_list|ifc|proparco|nca_register")
frame = frame.sort_values(["non_overture_evidence", "evidence_score"], ascending=False)
frame["africa_rank"] = range(1, len(frame) + 1)
frame["in_africa_20k"] = frame.africa_rank <= TARGET_AFRICA

COLS = ["firm_id", "firm_name", "country", "sector", "category", "selection_basis", "locality", "region", "n_locations",
        "website", "sources", "n_sources", "funding_record", "funders", "funding_details", "owners", "status", "status_evidence",
        "operating_status", "register_status", "web_status", "web_checked", "source_updated", "inception", "dissolved", "closure_details", "max_confidence", "clinical_lab",
        "wikidata_id", "overture_ids", "source_license", "evidence_score", "in_africa_20k"]
for c in COLS:
    if c not in frame:
        frame[c] = None
frame[COLS + ["firm_key", "lon", "lat"]].to_parquet(J("clean", "stem_firm_frame.parquet"), index=False)
frame[frame.country.eq("GH")][COLS].to_csv(J("coded", "stem_firms_ghana.csv"), index=False)
frame[frame.in_africa_20k][COLS].to_csv(J("coded", "stem_firms_africa_20k.csv"), index=False)

# long table: one row per firm x named funder, with the source that names it
fl = ex[ex.funders.fillna("").ne("")][["firm_id", "funders", "source", "funding_detail"]].copy()
fl["funder"] = fl.funders.str.split("|")
fl = fl.explode("funder")
fl["source"] = fl.source.str.replace("_funder_only", "", regex=False)
fl = fl.merge(frame[["firm_id", "firm_name", "country", "in_africa_20k"]], on="firm_id")
fl = fl[["firm_id", "firm_name", "country", "funder", "source", "funding_detail", "in_africa_20k"]].drop_duplicates(["firm_id", "funder", "source"])
fl.to_csv(J("coded", "stem_firm_funders.csv"), index=False)

a20 = frame[frame.in_africa_20k]
gh_ = frame[frame.country.eq("GH")]
summ = {"funder_links": len(fl), "distinct_funders": fl.funder.nunique(), "frame_firms_africa": len(frame), "frame_countries": frame.country.nunique(),
        "ghana_firms": len(gh_), "africa_20k_firms": len(a20), "africa_20k_countries": a20.country.nunique()}
for name, d in [("ghana", gh_), ("africa20k", a20)]:
    summ[f"{name}_with_funding_record"] = int(d.funding_record.sum())
    summ[f"{name}_with_named_funder"] = int(d.funders.fillna("").ne("").sum())
    for s in ["active (evidence)", "folded", "not operating (regulator)", "unknown"]:
        summ[f"{name}_status_{s}"] = int(d.status.eq(s).sum())
    summ[f"{name}_with_website"] = int(d.website.notna().sum())
    summ[f"{name}_multi_source"] = int(d.n_sources.gt(1).sum())
pd.Series(summ).to_csv(J("outputs", "tables", "stem_frame_summary.csv"), header=["value"])
print(pd.Series(summ).to_string())
print(a20.country.value_counts().head(12).to_string())
print(a20.sector.value_counts().head(12).to_string())
