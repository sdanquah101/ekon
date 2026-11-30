"""STEM firm frame: Ghana's National Communications Authority registers.

  * List of Authorised Internet/Public Data Service Providers as at Q2 2025 (PDF):
    company name, date of last authorisation, Operational / Not Operational.
  * List of Authorised Value Added Service Providers, 2016-2017 (XLSX): provider names.
Contact details in the PDF (addresses, phones, emails) are not extracted.

Writes clean/ghana_registers.parquet.

Usage: python -I scripts/25_ghana_registers.py
"""
import os
import re
import subprocess

import openpyxl
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
R = os.path.join(ROOT, "raw", "registers")
rows = []

t = subprocess.run(["pdftotext", "-layout", os.path.join(R, "nca_isps_q2_2025.pdf"), "-"], capture_output=True, text=True).stdout
section = None
cur = None
for line in t.splitlines():
    s = line.strip()
    if s in ("Internet / Public Data Service", "Internet / Public Data Service (Rural)", "Internet Hotspot"):
        section = s
    m = re.match(r"^\s*(\d+)\.\s+(.+?)(?:\s{2,}|\s+\d{1,2}\s*(?:st|nd|rd|th)\b|$)", line)
    if m and section:
        if cur:
            rows.append(cur)
        name = re.sub(r"\s+\d+\s*$", "", m.group(2)).strip()
        cur = {"firm_name": name, "register": "NCA authorised ISPs, Q2 2025", "service": section, "status_text": ""}
    if cur:
        if re.search(r"\bNot\b\s*$", s) or re.search(r"\bNot Operational\b", s):
            cur["status_text"] = "Not Operational"
        elif re.search(r"\bOperational\s*$", s) and cur["status_text"] != "Not Operational":
            # "Not" may sit on the line above "Operational"
            cur["status_text"] = cur["status_text"] or "Operational"
        y = re.search(r"\b(20\d\d)\b", s)
        if y and "auth_year" not in cur:
            cur["auth_year"] = y.group(1)
if cur:
    rows.append(cur)
# "Not" printed on one line and "Operational" on the next: re-scan pairs
for r in rows:
    if r["status_text"] == "":
        r["status_text"] = "unclear"

wb = openpyxl.load_workbook(os.path.join(R, "nca_vasps_2021.xlsx"), read_only=True, data_only=True)
vas = set()
for row in wb.worksheets[0].iter_rows(values_only=True):
    c = row[1]
    if isinstance(c, str) and not re.match(r"^\s*(\d+|VASP|LIST OF)", c) and len(c.strip()) > 2:
        vas.add(c.strip())
for n in sorted(vas):
    rows.append({"firm_name": n, "register": "NCA authorised value-added service providers, 2016-2017",
                 "service": "value-added services", "status_text": "authorised 2016-2017"})
df = pd.DataFrame(rows)
df.to_parquet(os.path.join(ROOT, "clean", "ghana_registers.parquet"), index=False)
print(df.groupby(["register", "status_text"]).size().to_string())
print(df.firm_name.head(20).tolist())
