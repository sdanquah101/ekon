"""STEM firm frame, step 2: STEM firms from Overture places.

Reads raw/overture/places_africa.parquet, keeps places in the STEM categories
below (decision D-029), removes public bodies, schools and generic names,
and merges branches of the same firm (same normalised name in the same
country) into one row with a location count. Emails and phone numbers are
not carried forward (data minimisation, D-030).

Writes clean/frame_overture.parquet (one row per firm per country).

Usage: python -I scripts/21_overture_stem_frame.py
"""
import os
import re
import unicodedata

import duckdb
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# category -> STEM sector group. Retail, repair, cafés, schools and generic shops are excluded.
STEM = {
    "software_development": "software and IT", "information_technology_company": "software and IT",
    "web_designer": "software and IT", "web_hosting_service": "software and IT", "it_consultant": "software and IT",
    "e_commerce_service": "software and IT", "computer_hardware_company": "hardware and electronics",
    "electronic_equipment_supplier": "hardware and electronics", "security_systems": "hardware and electronics",
    "automation_service": "engineering", "engineering_service": "engineering", "structural_engineer": "engineering",
    "mechanical_engineer": "engineering", "civil_engineer": "engineering", "industrial_equipment_manufacturer": "manufacturing (technical)",
    "chemical_plant": "manufacturing (technical)", "telecommunications_company": "telecoms and internet",
    "internet_service_provider": "telecoms and internet", "energy_company": "energy", "b2b_energy_and_utility_service": "energy",
    "solar_installation": "energy", "pharmaceutical_company": "pharma and biotech", "biotechnology_company": "pharma and biotech",
    "laboratory_testing": "labs and science services", "b2b_science_and_technology_service": "labs and science services",
    "medical_research_institute": "labs and science services", "diagnostic_imaging": "labs and science services",
    "environmental_or_ecological_service": "environmental engineering", "b2b_environmental_service": "environmental engineering",
    "coworking_space": "innovation hubs",
}
NOT_FIRM = re.compile(r"\b(?:universit|college|school|academ|polytechnic|institute of technology|ministr|department of|government|"
                      r"municipal|county council|district assembly|church|mosque|hospital|teaching|facult|embass|police|army|"
                      r"military|prison|association|union|societ|foundation|club|NGO|GDG|developer student|community|"
                      r"research\b[\w ]{0,30}\bcent(?:re|er)|training (?:institute|cent(?:re|er))|IPMC)\w*\b", re.I)
GENERIC = re.compile(r"^(it|ict|engineering|engineering services?|computer|computers|software|solar|energy|laboratory|lab|"
                     r"telecom|internet|web design|pharmacy|pharmaceuticals?|electronics?|shop|office|company|services?)$", re.I)
LEGAL = re.compile(r"\b(ltd|limited|plc|llc|inc|pty|sarl|sa|sas|gmbh|co|company|group|holdings?|enterprises?|ventures?|"
                   r"technologies|technology|tech|solutions|services|international|africa|ghana|nigeria|kenya)\b\.?", re.I)


def norm(name):
    s = unicodedata.normalize("NFKD", str(name)).encode("ascii", "ignore").decode().lower()
    s = re.sub(r"[^a-z0-9 ]", " ", s)
    core = LEGAL.sub(" ", s)
    core = re.sub(r"\s+", " ", core).strip()
    return core or re.sub(r"\s+", " ", s).strip()


con = duckdb.connect()
cats = ",".join(f"'{c}'" for c in STEM)
# Name-based selection (D-033): STEM words in the name, within generic business categories only.
NAME_STEM = (r"(?i)\b(technolog|tech\b|software|systems|engineer|solar|pharma|labs?\b|laborator|digital|ict\b|networks?\b|"
             r"electronic|robotic|biotech|energy|telecom|computing|data\b|analytics|innovation|automation|cyber ?security|"
             r"fintech|agritech|healthtech|edtech|aerospace|satellite|drone|semiconductor|chemicals?\b|scientific|geospatial|geotech)")
GENERIC_CATS = (r"^(professional_service|business.*|b2b_.*|.*consultant.*|corporate_office|.*manufactur.*|industrial.*|"
                r"construction_service|building_or_construction_service|commercial_industrial|engineering.*|"
                r"it_service_and_computer_repair|internet_marketing_service|agricultural_service|home_security|security_systems)$")
d = con.execute(f"""SELECT CASE WHEN category IN ({cats}) THEN 'category' ELSE 'name' END AS selection_basis, id, name, category, alt_categories, country, region, locality,
       websites[1] AS website, socials[1] AS social, operating_status, confidence, brand_wikidata,
       array_to_string(list_distinct(source_datasets), '|') AS source_dataset,
       array_to_string(list_distinct(list_filter(source_licenses, lambda x: x IS NOT NULL)), '|') AS source_license,
       list_max(source_update_times) AS source_updated, lon, lat
  FROM 'raw/overture/places_africa.parquet'
  WHERE name IS NOT NULL AND (category IN ({cats})
     OR (regexp_matches(name, '{NAME_STEM}') AND (category IS NULL OR regexp_matches(category, '{GENERIC_CATS}'))))""").df()
d.loc[d.category.eq("building_or_construction_service") & ~d.name.str.contains("engineer", case=False), "selection_basis"] = "drop"
d = d[d.selection_basis != "drop"]
NAME_SECTOR = [("software and IT", r"software|tech|digital|ict|data|analytics|computing|cyber|network|systems"),
               ("energy", r"solar|energy|power"), ("pharma and biotech", r"pharma|biotech"),
               ("labs and science services", r"lab|scientific"), ("engineering", r"engineer|automation|robotic|geotech"),
               ("telecoms and internet", r"telecom|satellite"), ("hardware and electronics", r"electronic|semiconductor|drone"),
               ("manufacturing (technical)", r"chemical")]
n0 = len(d)
d["sector"] = d.category.map(STEM)
for sec, pat in NAME_SECTOR[::-1]:
    d.loc[d.sector.isna() & d.name.str.contains(pat, case=False), "sector"] = sec
d["sector"] = d.sector.fillna("other STEM (name-based)")
d = d[~d.name.str.contains(NOT_FIRM.pattern, flags=re.I) & ~d.name.str.strip().str.match(GENERIC) & (d.name.str.len() >= 3)]
d = d[d.country.notna()]
# retail, cafés and dealers are not STEM producers (D-029); public research bodies are not firms
RETAIL = (r"\b(?:pharmac(?:y|ie|ies)|chemist|drug ?store|cyber|hotspot|caf[eé]|dealership|shop|store|boutique|supermarket|"
          r"supermart|mart|mall|market|phone repair|repairs?|print(?:ing|ers?)?|copiers?|tyres?|tires?|radio|fm|timber|"
          r"janitorial|lpg|fuel|filling station|petroleum|oil (?:and|&) gas|gas|gaz|dealers?|spares|plant hire|hire|"
          r"advertising|pr|stationery|pet\w*|apparel|motors?|distribut\w*|security services|guarding|optometr\w*|"
          r"detergents?|mining supplies|truck\w*|trading)s?\b")  # round-3 additions (D-041)  # round-1 QA additions (D-039)
PUBLIC = r"\b(?:institution of|society of|NHLS|CSIR|council for scientific|national|authority|agency|commission|centre national|office national|institut(?:e)?\b(?! of technology)|[eé]cole|lyc[eé]e|formation|training cent(?:er|re))\b"
d = d[~d.name.str.contains(RETAIL, case=False) & ~d.name.str.contains(PUBLIC, case=False)]
d = d[(d.confidence >= 0.3) | d.website.notna()]
# public and academic bodies identified by their web domain (round-1 QA, D-039)
d = d[~d.website.fillna("").str.contains(r"\.gov\b|\.gov\.|\.gouv\.|\.edu\b|\.edu\.|\.ac\.[a-z]{2}\b|\.mil\.", case=False)]  # drop weak records that also lack a website
CLIN = r"(?:analyses? m[eé]dicales|medical lab|pathology|patholog|blood test|diagnostic|clinic|clinique|imaging|radiolog|scan)"
d["clinical_lab"] = d.category.isin(["laboratory_testing", "diagnostic_imaging", "medical_research_institute"]) & d.name.str.contains(CLIN, case=False)
d["name_key"] = d.name.map(norm)
d = d[d.name_key.str.len() >= 2]
# "<Brand> <place> Branch" listings collapse to the brand (D-041)
br = d.name.str.contains(r"\b(?:branch|outlet|service cent(?:re|er)|office)\b", case=False)
d.loc[br, "name_key"] = d.loc[br, "name"].map(lambda n: norm(n.split()[0]))

SOCIALD = r"facebook|instagram|linkedin|twitter|x\.com|wa\.me|whatsapp|linktr|youtube|tiktok|blogspot|google|business\.site|yellowpages|hotfrog|bookipi|yolasite|wixsite"
dom = d.website.fillna("").str.lower().str.replace(r"^https?://(www\.)?", "", regex=True).str.split("/").str[0]
d["domain"] = dom.where(dom.ne("") & ~dom.str.contains(SOCIALD), None)
# firms sharing a domain inherit the most common name key of that domain (branch merge, D-040)
dk = d[d.domain.notna()].groupby(["country", "domain"]).name_key.agg(lambda x: x.mode().iloc[0])
d["name_key"] = [dk.get((c, m), k) if m else k for c, m, k in zip(d.country, d.domain, d.name_key)]
g = d.sort_values("confidence", ascending=False).groupby(["country", "name_key"], sort=False)
firms = g.agg(
    name=("name", "first"), selection_basis=("selection_basis", lambda x: "category" if (x == "category").any() else "name"),
    sector=("sector", lambda s: s.mode().iloc[0]), category=("category", lambda s: s.mode().iloc[0] if s.notna().any() else None),
    n_locations=("id", "size"), overture_ids=("id", lambda s: "|".join(s.head(20))), locality=("locality", "first"),
    region=("region", "first"), clinical_lab=("clinical_lab", "max"), website=("website", lambda s: s.dropna().iloc[0] if s.notna().any() else None),
    social=("social", lambda s: s.dropna().iloc[0] if s.notna().any() else None),
    max_confidence=("confidence", "max"), mean_confidence=("confidence", "mean"),
    n_closed=("operating_status", lambda s: int((s == "permanently_closed").sum())),
    n_open=("operating_status", lambda s: int((s == "open").sum())),
    operating_status=("operating_status", lambda s: s.mode().iloc[0] if s.notna().any() else None),
    brand_wikidata=("brand_wikidata", lambda s: s.dropna().iloc[0] if s.notna().any() else None),
    source_dataset=("source_dataset", lambda s: "|".join(sorted(set("|".join(s.dropna()).split("|")) - {""}))),
    source_license=("source_license", lambda s: "|".join(sorted(set("|".join(s.dropna()).split("|")) - {""}))),
    source_updated=("source_updated", "max"), lon=("lon", "first"), lat=("lat", "first"),
).reset_index()
firms.to_parquet(os.path.join(ROOT, "clean", "frame_overture.parquet"), index=False)
print(f"{n0} STEM-category places -> {len(d)} after filters -> {len(firms)} firms")
print(firms.groupby("country").size().sort_values(ascending=False).head(15).to_string())
print(firms.sector.value_counts().to_string())
print("Ghana:", int((firms.country == "GH").sum()))
