"""Section 5.2: build a name x country -> P(female) lookup from WGND 2.0.

Order of evidence (decisions log D-004):
  1. name-gender-code   (name + country; probability = WGND weight for F)
  2. name-gender-code_langexp  (non-conflicting name, expanded to countries sharing a language; P = 1 or 0)
  3. name-gender_nocode (names with no known conflict anywhere; P = 1 or 0)
  4. pooled             (name found in name-gender-code for other countries only;
                         P = mean of the per-country female weights)
Anything else is "unknown".

Writes clean/gender_lookup.parquet with columns: given, code, p_female, src.
Only names that occur in the extracted OpenAlex data are kept.

Usage: python -I scripts/02_gender_lookup.py
"""
import glob
import os

import duckdb

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W = os.path.join(ROOT, "raw", "wgnd")
OA = os.path.join(ROOT, "raw", "openalex")
OUT = os.path.join(ROOT, "clean", "gender_lookup.parquet")
os.makedirs(os.path.dirname(OUT), exist_ok=True)

files = glob.glob(os.path.join(OA, "*.parquet")) + glob.glob(os.path.join(OA, "*_years", "*.parquet"))
con = duckdb.connect()
con.execute(f"""
CREATE TABLE needed AS
SELECT DISTINCT lower(given) AS given, unnest(string_split(author_countries, '|')) AS code
FROM read_parquet({files!r}) WHERE given IS NOT NULL;
-- authors with no listed country still need a lookup
INSERT INTO needed SELECT DISTINCT lower(given), '' FROM read_parquet({files!r})
  WHERE given IS NOT NULL AND (author_countries IS NULL OR author_countries = '');

CREATE TABLE code AS SELECT lower(name) AS name, code,
   sum(CASE WHEN gender='F' THEN wgt ELSE 0 END) AS pf,
   sum(CASE WHEN gender IN ('F','M') THEN wgt ELSE 0 END) AS pfm,
   sum(wgt) AS ptot
 FROM read_csv('{W}/wgnd_2_0_name-gender-code.csv', header=true, all_varchar=false)
 GROUP BY 1, 2;
CREATE TABLE langexp AS SELECT lower(name) AS name, code,
   max(CASE WHEN gender='F' THEN 1 ELSE 0 END) AS isf, count(DISTINCT gender) AS ng
 FROM read_csv('{W}/wgnd_2_0_name-gender-code_langexp.csv', header=true)
 WHERE gender IN ('F','M') GROUP BY 1, 2;
CREATE TABLE nocode AS SELECT lower(name) AS name,
   max(CASE WHEN gender='F' THEN 1 ELSE 0 END) AS isf, count(DISTINCT gender) AS ng
 FROM read_csv('{W}/wgnd_2_0_name-gender_nocode.csv', header=true)
 WHERE gender IN ('F','M') GROUP BY 1;
CREATE TABLE pooled AS SELECT name, avg(pf / ptot) AS pf FROM code GROUP BY 1;

COPY (
 SELECT n.given, n.code,
   CASE WHEN c.name IS NOT NULL THEN c.pf / c.ptot
        WHEN l.name IS NOT NULL AND l.ng = 1 THEN l.isf
        WHEN nc.name IS NOT NULL AND nc.ng = 1 THEN nc.isf
        WHEN p.name IS NOT NULL THEN p.pf END AS p_female,
   CASE WHEN c.name IS NOT NULL THEN 'code'
        WHEN l.name IS NOT NULL AND l.ng = 1 THEN 'langexp'
        WHEN nc.name IS NOT NULL AND nc.ng = 1 THEN 'nocode'
        WHEN p.name IS NOT NULL THEN 'pooled' ELSE 'none' END AS src
 FROM (SELECT DISTINCT given, code FROM needed) n
 LEFT JOIN code c ON c.name = n.given AND c.code = n.code
 LEFT JOIN langexp l ON l.name = n.given AND l.code = n.code
 LEFT JOIN nocode nc ON nc.name = n.given
 LEFT JOIN pooled p ON p.name = n.given
) TO '{OUT}' (FORMAT parquet);
""")
print(con.execute(f"SELECT src, count(*) FROM read_parquet('{OUT}') GROUP BY 1 ORDER BY 2 DESC").fetchall())
