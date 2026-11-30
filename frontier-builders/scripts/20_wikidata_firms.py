"""STEM firm frame: African businesses from Wikidata (CC0).

For each African country, queries the Wikidata SPARQL endpoint for items that
are an instance of a subclass of business (Q4830453) with that country (P17),
returning label, industry (P452) labels, instance-of labels, inception (P571),
dissolved/abolished date (P576), official website (P856), headquarters city
(P159) label, owner (P127) and investor (P1951) labels. No person-level fields
(founders, CEOs) are requested.

One query per country, 3 s apart, descriptive user agent, as the Wikidata
query service policy asks. Writes raw/wikidata/<QID>.json and
clean/wikidata_africa_firms.parquet.

Usage: python -I scripts/20_wikidata_firms.py
"""
import json
import os
import time

import pandas as pd
import requests

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, "raw", "wikidata")
os.makedirs(RAW, exist_ok=True)
EP = "https://query.wikidata.org/sparql"
HDR = {"Accept": "application/sparql-results+json", "User-Agent": "frontier-builders-research/0.1 (academic research project)"}


def sparql(q, timeout=120):
    for attempt in range(5):
        r = requests.get(EP, params={"query": q}, headers=HDR, timeout=timeout)
        if r.status_code == 200:
            return r.json()["results"]["bindings"]
        time.sleep(10 * (attempt + 1))
    raise RuntimeError(f"{r.status_code}: {r.text[:200]}")


countries = sparql("""SELECT DISTINCT ?c ?iso ?cLabel WHERE { ?c wdt:P30 wd:Q15; wdt:P297 ?iso; wdt:P31 wd:Q6256.
  SERVICE wikibase:label { bd:serviceParam wikibase:language "en". } }""")
countries = {b["c"]["value"].rsplit("/", 1)[-1]: (b["iso"]["value"], b["cLabel"]["value"]) for b in countries}
print(len(countries), "African countries", flush=True)

Q = """SELECT ?f ?fLabel
  (GROUP_CONCAT(DISTINCT ?indL; separator="|") AS ?industries)
  (GROUP_CONCAT(DISTINCT ?instL; separator="|") AS ?instances)
  (MIN(?inc) AS ?inception) (MIN(?dis) AS ?dissolved)
  (SAMPLE(?web) AS ?website) (SAMPLE(?hqL) AS ?hq)
  (GROUP_CONCAT(DISTINCT ?ownL; separator="|") AS ?owners)
  (GROUP_CONCAT(DISTINCT ?invL; separator="|") AS ?investors)
WHERE {
  ?f wdt:P17 wd:%s; wdt:P31 ?inst. ?inst wdt:P279* wd:Q4830453.
  OPTIONAL { ?f wdt:P452 ?ind. ?ind rdfs:label ?indL. FILTER(LANG(?indL)="en") }
  OPTIONAL { ?inst rdfs:label ?instL. FILTER(LANG(?instL)="en") }
  OPTIONAL { ?f wdt:P571 ?inc. } OPTIONAL { ?f wdt:P576 ?dis. }
  OPTIONAL { ?f wdt:P856 ?web. }
  OPTIONAL { ?f wdt:P159 ?hqi. ?hqi rdfs:label ?hqL. FILTER(LANG(?hqL)="en") }
  OPTIONAL { ?f wdt:P127 ?own. ?own rdfs:label ?ownL. FILTER(LANG(?ownL)="en") }
  OPTIONAL { ?f wdt:P1951 ?inv. ?inv rdfs:label ?invL. FILTER(LANG(?invL)="en") }
  SERVICE wikibase:label { bd:serviceParam wikibase:language "en,fr,ar,pt". }
} GROUP BY ?f ?fLabel"""

rows = []
for qid, (iso, name) in sorted(countries.items(), key=lambda x: x[1][0]):
    fn = os.path.join(RAW, f"{qid}.json")
    if os.path.exists(fn):
        b = json.load(open(fn))
    else:
        try:
            b = sparql(Q % qid, timeout=180)
        except Exception as e:  # report and continue; large countries may time out
            print(iso, "FAILED", str(e)[:120], flush=True)
            continue
        json.dump(b, open(fn, "w"))
        time.sleep(3)
    for x in b:
        g = lambda k: x.get(k, {}).get("value")
        rows.append({"wikidata_id": g("f").rsplit("/", 1)[-1], "name": g("fLabel"), "country": iso,
                     "industries": g("industries"), "instances": g("instances"), "inception": g("inception"),
                     "dissolved": g("dissolved"), "website": g("website"), "hq": g("hq"),
                     "owners": g("owners"), "investors": g("investors")})
    print(iso, len(b), flush=True)
df = pd.DataFrame(rows).drop_duplicates(["wikidata_id", "country"])
df.to_parquet(os.path.join(ROOT, "clean", "wikidata_africa_firms.parquet"), index=False)
print(len(df), "rows")
