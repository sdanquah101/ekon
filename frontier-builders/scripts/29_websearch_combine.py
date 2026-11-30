"""Ghana web-search enrichment, full run: combine pilot and full batches, harmonise
codes across researchers, and merge the enrichment into the Ghana firm list.

Harmonisation (decisions_log D-043):
  1. identity "no" with zero searches  -> "not searched" (the shared search cap ran out;
     "no" must mean searched and not found). These firms are re-queued.
  2. "active" resting only on year/month folders in upload paths -> "likely active".
  3. "likely closed" resting only on a dead Google business.site page -> "unknown"
     (Google closed all business.site pages in 2024).
  4. Dead or parked website, from the single liveness check in script 26, with no dated
     activity since 2023 and status "unknown" -> "likely closed". Researchers coded
     unresolvable domains inconsistently; this applies one rule to all.
  5. Manual overrides in coded/websearch_full/overrides.csv (firm_id, field, value, reason).

Writes:
  coded/websearch_full/results_all.csv      one row per firm (1,004), harmonised
  coded/websearch_full/requeue.csv          firms still to search
  coded/stem_firms_ghana_enriched.csv       Ghana list + ws_* columns
  outputs/tables/websearch_full_yield.csv, websearch_full_status_change.csv

Usage: python -I scripts/29_websearch_combine.py
"""
import glob
import os
import re

import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
C = os.path.join(ROOT, "coded")
FULL = os.path.join(C, "websearch_full")
read = lambda p: pd.read_csv(p, dtype=str, keep_default_na=False)

cols = ["firm_id", "firm_name", "identity_confirmed", "activity", "is_stem_firm", "sector_found", "founded_year",
        "funding_found", "funders", "funding_events", "status", "latest_activity_date", "status_evidence",
        "evidence_urls", "searches_used", "pages_read", "notes"]
parts = []
for f in sorted(glob.glob(os.path.join(C, "websearch_pilot", "results_batch_*.csv"))):
    parts.append(read(f)[cols].assign(run="pilot", batch="p" + f[-5:-4]))
for f in sorted(glob.glob(os.path.join(FULL, "results_batch_*.csv"))):
    parts.append(read(f)[cols].assign(run="full", batch=f[-6:-4]))
r = pd.concat(parts, ignore_index=True)
# re-run batches (requeue) supersede earlier rows for the same firm
r = r.drop_duplicates("firm_id", keep="last").reset_index(drop=True)
r["status_raw"] = r.status
r["harmonised"] = ""


def flag(mask, field, value, why):
    r.loc[mask, field] = value
    r.loc[mask, "harmonised"] = (r.loc[mask, "harmonised"] + "; " + why).str.lstrip("; ")
    return int(mask.sum())


searches = pd.to_numeric(r.searches_used, errors="coerce").fillna(0)
year = pd.to_numeric(r.latest_activity_date.str[:4], errors="coerce")
log = {}
log["1_not_searched"] = flag(r.identity_confirmed.eq("no") & searches.eq(0), "identity_confirmed", "not searched",
                             "no search: cap reached")
nourl = (r.status_evidence + " " + r.notes).str.replace(r"\S*https?://\S+", " ", regex=True)  # regulator PDFs sit in /uploads/
upload = nourl.str.contains(r"upload(?:ed)? (?:path|folder|date)s?|media upload|image path|uploaded 20\d\d|upload paths?",
                            case=False, regex=True)
nca_op = nourl.str.contains(r"(?<!Not )\bOperational\b", regex=True)  # regulator listing is dated evidence in itself
log["2_upload_dates"] = flag(r.status.eq("active") & upload & ~nca_op, "status", "likely active", "date from upload path only")
bsite = r.status.eq("likely closed") & r.status_evidence.str.contains("business.site", case=False) & year.isna()
log["3_business_site"] = flag(bsite, "status", "unknown", "dead business.site page only")

g = read(os.path.join(C, "stem_firms_ghana.csv"))
web = g.set_index("firm_id").web_status
dead_site = r.firm_id.map(web).isin(["dead", "parked"])
log["4_dead_site"] = flag(r.status.eq("unknown") & dead_site & (year.isna() | (year < 2024)), "status",
                          "likely closed", "dead/parked site in liveness check, no activity since 2023")

ov_path = os.path.join(FULL, "overrides.csv")
if os.path.exists(ov_path):
    ov = read(ov_path)
    for _, o in ov.iterrows():
        m = r.firm_id.eq(o.firm_id)
        flag(m, o.field, o.value, "override: " + o.reason)
    log["5_overrides"] = len(ov)
print("harmonisation:", log)

r.drop(columns=[]).to_csv(os.path.join(FULL, "results_all.csv"), index=False)
missing = sorted(set(g.firm_id) - set(r.firm_id))
rq = pd.concat([r[r.identity_confirmed.eq("not searched")][["firm_id"]],
                pd.DataFrame({"firm_id": missing})], ignore_index=True)
rq = g[g.firm_id.isin(rq.firm_id)][["firm_id", "firm_name", "locality", "sector", "category", "website", "sources",
                                     "status", "funders"]]
rq.to_csv(os.path.join(FULL, "requeue.csv"), index=False)
print("firms with results:", len(r), "| still to search:", len(rq), "(never run:", len(missing), ")")

# merge into the Ghana list
ws = r.set_index("firm_id").add_prefix("ws_")
e = g.merge(ws, left_on="firm_id", right_index=True, how="left").fillna("")
split = lambda s: [x.strip() for x in re.split(r"\||;", s) if x.strip()]
e["funders_all"] = [" | ".join(dict.fromkeys(split(a) + split(b))) for a, b in zip(e.funders, e.ws_funders)]
e["funding_any"] = ((e.funding_record == "True") | (e.ws_funding_found == "yes")).map({True: "yes", False: "no"})
# final status: web-search code where it has evidence, else the frame's own status
frame_map = {"active (evidence)": "likely active", "folded": "closed", "not operating (regulator)": "likely closed"}
e["status_final"] = [w if w not in ("", "unknown") else frame_map.get(f, "unknown") for w, f in zip(e.ws_status, e.status)]
e["stem_final"] = e.ws_is_stem_firm.replace("", "not checked")
e.to_csv(os.path.join(C, "stem_firms_ghana_enriched.csv"), index=False)

n = len(e)
had = e.ws_identity_confirmed.ne("")
y = {
    "firms_in_list": n, "firms_with_websearch_row": int(had.sum()),
    "identity_yes": int(e.ws_identity_confirmed.eq("yes").sum()),
    "identity_ambiguous": int(e.ws_identity_confirmed.eq("ambiguous").sum()),
    "identity_no": int(e.ws_identity_confirmed.eq("no").sum()),
    "identity_not_searched": int(e.ws_identity_confirmed.eq("not searched").sum()),
    "stem_yes": int(e.ws_is_stem_firm.eq("yes").sum()), "stem_no": int(e.ws_is_stem_firm.eq("no").sum()),
    "stem_unclear": int(e.ws_is_stem_firm.eq("unclear").sum()),
    "funding_found_websearch": int(e.ws_funding_found.eq("yes").sum()),
    "funding_found_new": int((e.ws_funding_found.eq("yes") & e.funding_record.ne("True")).sum()),
    "funding_any_final": int(e.funding_any.eq("yes").sum()),
    "status_dated_evidence": int(e.ws_latest_activity_date.str.match(r"^\d{4}").sum()),
    "founded_year_found": int(e.ws_founded_year.str.match(r"^\d{4}").sum()),
    "searches_total": int(pd.to_numeric(e.ws_searches_used, errors="coerce").sum()),
    "pages_total": int(pd.to_numeric(e.ws_pages_read, errors="coerce").sum()),
}
for s in ["active", "likely active", "likely closed", "closed", "unknown"]:
    y["status_final_" + s.replace(" ", "_")] = int(e.status_final.eq(s).sum())
y.update({"harmonised_" + k: v for k, v in log.items()})
T = os.path.join(ROOT, "outputs", "tables")
pd.Series(y).to_csv(os.path.join(T, "websearch_full_yield.csv"), header=["value"])
print(pd.Series(y).to_string())
fund = e[e.funding_any.eq("yes")][["firm_id", "firm_name", "ws_sector_found", "funders_all", "ws_funding_events",
                                    "funding_details", "status_final"]]
fund.to_csv(os.path.join(T, "websearch_full_funded_firms.csv"), index=False)
ct = pd.crosstab(e.status, e.status_final, margins=True)
ct.to_csv(os.path.join(T, "websearch_full_status_change.csv"))
print(ct.to_string())
print(pd.crosstab(e.sector, e.stem_final, margins=True).to_string())

# possible duplicate firms: the frame's name matching missed some (e.g. "SMSGH" = Hubtel).
# Flag pairs that share a website domain, or whose evidence URLs share the firm's own domain,
# or whose names are near-identical. For review only; nothing is merged automatically.
from rapidfuzz import fuzz

dom = lambda u: re.sub(r"^www\.", "", re.sub(r"^https?://", "", u.strip().lower()).split("/")[0])
SOCIAL = re.compile(r"facebook|instagram|linktr|twitter|x\.com|youtube|tiktok|wa\.me|google|business\.site|jiji|"
                    r"linkedin|paystack|wixsite|blogspot|wordpress\.com|nca\.org|fdaghana|ifc\.org|wikipedia|"
                    r"wikidata|nca\.org\.gh", re.I)
norm = lambda s: re.sub(r"\b(ltd|limited|ghana|gh|company|co|group|services?|solutions?|enterprise|technolog\w*)\b",
                        "", re.sub(r"[^a-z0-9 ]", " ", s.lower())).split()
rows = []
d = e[["firm_id", "firm_name", "website", "ws_evidence_urls", "ws_identity_confirmed"]].copy()
d["site"] = d.website.map(lambda u: dom(u) if u and not SOCIAL.search(u) else "")
by_site = d[d.site.ne("")].groupby("site").firm_id.apply(list)
for s, ids in by_site.items():
    for i in range(1, len(ids)):
        rows.append((ids[0], ids[i], "same website: " + s))
names = {f: " ".join(norm(n)) for f, n in zip(d.firm_id, d.firm_name)}
ids = [f for f in d.firm_id if len(names[f]) >= 4]
for i, a in enumerate(ids):
    for b in ids[i + 1:]:
        if fuzz.ratio(names[a], names[b]) >= 92 or names[a].replace(" ", "") == names[b].replace(" ", ""):
            rows.append((a, b, f"near-identical name: {names[a]} / {names[b]}"))
        else:
            ta, tb = names[a].split(), names[b].split()
            short, long_ = (ta, tb) if len(ta) <= len(tb) else (tb, ta)
            if long_[:len(short)] == short and len("".join(short)) >= 6:
                rows.append((a, b, f"name is a prefix: {' '.join(short)} / {' '.join(long_)}"))
# a firm's own website cited as evidence for another confirmed firm (renames such as SMSGH -> Hubtel)
site_of = d[d.site.ne("")].set_index("site").firm_id
for f, urls, idc in zip(d.firm_id, d.ws_evidence_urls, d.ws_identity_confirmed):
    if idc != "yes":
        continue
    for u in set(dom(x) for x in urls.split() if x.startswith("http")):
        if u in site_of.index:
            for g_id in ([site_of[u]] if isinstance(site_of[u], str) else list(site_of[u])):
                if g_id != f:
                    rows.append((g_id, f, "own website cited as evidence: " + u))
# renames stated by the researcher: "rebranded as X", "formerly X", "now trades as X"
first_tok = {}
for f in ids:
    first_tok.setdefault(names[f].replace(" ", ""), []).append(f)
txt = dict(zip(e.firm_id, e.ws_activity + " " + e.ws_notes))
for f, t in txt.items():
    for m in re.finditer(r"(?:rebrand\w*|renamed|formerly|now trades as|now known as|trades as)\s+(?:as\s+|to\s+)?([A-Za-z0-9][\w&-]+)", t, re.I):
        for g_id in first_tok.get(" ".join(norm(m.group(1))).replace(" ", ""), []):
            if g_id != f:
                rows.append((f, g_id, "rename noted: " + m.group(0)[:60]))
dup = pd.DataFrame(rows, columns=["firm_id_a", "firm_id_b", "reason"]).drop_duplicates(["firm_id_a", "firm_id_b"])
nm = d.set_index("firm_id").firm_name
dup["name_a"], dup["name_b"] = dup.firm_id_a.map(nm), dup.firm_id_b.map(nm)
dup.to_csv(os.path.join(FULL, "possible_duplicates.csv"), index=False)
print("possible duplicate pairs:", len(dup))
print(dup[["name_a", "name_b", "reason"]].to_string(index=False))
