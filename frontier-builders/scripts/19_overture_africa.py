"""STEM firm frame, step 1: extract all Overture Maps places in Africa.

Overture Maps Foundation places, release 2026-11-18.0, read anonymously from the
public S3 bucket. Keeps places whose address country is an African country
(or, where the address has no country, whose point falls in Africa's bounding
box; those are kept with country = NULL). Writes raw/overture/places_africa.parquet
and clean/overture_africa_categories.csv (counts by country and category).

Licences: each record keeps its source dataset and licence (Overture places
are released under CDLA-Permissive-2.0; some sources carry their own terms).

Usage: python -I scripts/19_overture_africa.py
"""
import os
import time

import duckdb

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "raw", "overture")
os.makedirs(OUT, exist_ok=True)
RELEASE = "2026-11-18.0"
AFRICA = ["DZ", "AO", "BJ", "BW", "BF", "BI", "CV", "CM", "CF", "TD", "KM", "CG", "CD", "CI", "DJ", "EG", "GQ", "ER", "SZ",
          "ET", "GA", "GM", "GH", "GN", "GW", "KE", "LS", "LR", "LY", "MG", "MW", "ML", "MR", "MU", "MA", "MZ", "NA", "NE",
          "NG", "RW", "ST", "SN", "SC", "SL", "SO", "ZA", "SS", "SD", "TZ", "TG", "TN", "UG", "ZM", "ZW", "EH", "RE", "YT"]

t = time.time()
con = duckdb.connect()
con.execute("INSTALL httpfs; LOAD httpfs; INSTALL spatial; LOAD spatial;")
con.execute("CREATE OR REPLACE SECRET anon (TYPE s3, PROVIDER config, KEY_ID '', SECRET '', REGION 'us-west-2');")
con.execute("SET threads TO 8;")
src = f"s3://overturemaps-us-west-2/release/{RELEASE}/theme=places/type=place/*"
codes = ",".join(f"'{c}'" for c in AFRICA)
con.execute(f"""
COPY (
  SELECT id,
         names."primary" AS name,
         taxonomy."primary" AS category,
         array_to_string(taxonomy.hierarchy, '>') AS category_path,
         array_to_string(taxonomy.alternates, '|') AS alt_categories,
         basic_category,
         addresses[1].country AS country,
         addresses[1].region AS region,
         addresses[1].locality AS locality,
         addresses[1].freeform AS address,
         websites, socials, emails, phones,
         operating_status, confidence,
         brand.wikidata AS brand_wikidata,
         list_transform(sources, lambda s: s.dataset) AS source_datasets,
         list_transform(sources, lambda s: s.license) AS source_licenses,
         list_transform(sources, lambda s: s.update_time) AS source_update_times,
         (bbox.xmin + bbox.xmax) / 2 AS lon, (bbox.ymin + bbox.ymax) / 2 AS lat
  FROM read_parquet('{src}')
  WHERE bbox.xmin BETWEEN -26 AND 64 AND bbox.ymin BETWEEN -47 AND 38
    AND (addresses[1].country IN ({codes}) OR addresses[1].country IS NULL)
) TO '{OUT}/places_africa.parquet' (FORMAT parquet, COMPRESSION zstd)
""")
print("extracted in", round(time.time() - t), "s", flush=True)
con.execute(f"""
COPY (SELECT country, category, basic_category, count(*) AS n FROM read_parquet('{OUT}/places_africa.parquet')
      GROUP BY ALL ORDER BY n DESC) TO '{ROOT}/clean/overture_africa_categories.csv' (HEADER)
""")
print(con.execute(f"SELECT count(*), count(DISTINCT country) FROM read_parquet('{OUT}/places_africa.parquet')").fetchall())
