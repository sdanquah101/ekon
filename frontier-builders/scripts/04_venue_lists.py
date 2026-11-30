"""Workstream B step 3: fixed lists of leading venues from published rankings.

  * Nature Index journal list (nature.com/nature-index/faq, question 18): the
    journals and proceedings Nature Index counts, chosen by panels of researchers.
  * CORE 2023 conference ranking, rank A* (portal.core.edu.au), for computer science.

Saves raw copies to raw/venues and writes clean/leading_venues.csv
(list, venue_name, venue_key).

Usage: python -I scripts/04_venue_lists.py
"""
import html
import io
import os
import re
from datetime import datetime, timezone

import pandas as pd
import requests

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, "raw", "venues")
os.makedirs(RAW, exist_ok=True)


def key(s):
    s = html.unescape(str(s)).lower().replace("&", "and")
    s = re.sub(r"\(.*?\)", " ", s)
    s = re.sub(r"[^a-z0-9 ]", " ", s)
    s = re.sub(r"^the ", "", re.sub(r"\s+", " ", s).strip())
    return s


ni_url = "https://www.nature.com/nature-index/faq"
t = requests.get(ni_url, timeout=60).text
with open(os.path.join(RAW, "nature_index_faq.html"), "w") as f:
    f.write(t)
i = t.find('id="journals"')
txt = html.unescape(re.sub(r"\s+", " ", re.sub("<[^>]+>", "\n", t[i:i + 80000])))
seg = txt.split("following", 1)[1]
names = re.findall(r"([A-Z][^()]*?(?:\([A-Z][A-Za-z/ ]+\))?) \(\d+ articles\)", seg)
names = [n.strip(" :") for n in names]
ni = pd.DataFrame({"list": "Nature Index", "venue_name": names})

core_url = ("https://portal.core.edu.au/conf-ranks/?search=&by=all&source=CORE2023"
            "&sort=arank&page=1&do=Export")
c = requests.get(core_url, timeout=60).text
with open(os.path.join(RAW, "core2023_export.csv"), "w") as f:
    f.write(c)
core = pd.read_csv(io.StringIO(c), header=None,
                   names=["id", "title", "acronym", "source", "rank", "primary", "for1", "for2", "for3"])
core = core[core["rank"] == "A*"]
cr = pd.DataFrame({"list": "CORE2023 A*", "venue_name": core.title.values, "acronym": core.acronym.values})

out = pd.concat([ni, cr], ignore_index=True)
out["venue_key"] = out.venue_name.map(key)
out["retrieved_utc"] = datetime.now(timezone.utc).isoformat()
out.to_csv(os.path.join(ROOT, "clean", "leading_venues.csv"), index=False)
print(out.groupby("list").size())
