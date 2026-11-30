# STEM firm frame: protocol

Fixed on 30 November 2026, after the user widened Workstream F from "funded startups" to "all firms in the STEM space, with their funders and whether they still exist". Later changes go in `decisions_log.md`.

**Targets:** about 1,000 firms in Ghana and 20,000 across Africa. This is a sampling frame for the builder study, not a census: it lists firms, their sector, location, funders where public, and an operating-status signal. It holds no founder or employee data.

## Population
A firm is a private or commercial organisation, of any age or size, whose main activity is in a STEM field. The fields are:
- software and IT
- hardware and electronics
- engineering
- technical manufacturing
- telecoms and internet
- energy
- pharmaceuticals and biotech
- laboratories and science services
- environmental engineering
- technology startups, including fintech, healthtech, agritech and similar

**Excluded:**
- retail and repair: phone shops, electronics stores, pharmacies, computer repair, internet cafés
- schools, universities and training centres
- government bodies and public research councils
- NGOs, associations, clubs and communities
- banks and other financial firms, except fintechs
- mining
- investment funds

## Sources, in order of evidence
| Source | Licence and terms | What it gives |
|---|---|---|
| Overture Maps places, release 2026-11-18.0 | CDLA-Permissive-2.0; each record keeps its source dataset and licence | Firms by business category and location; website; `operating_status` (open, temporarily_closed, permanently_closed); confidence; last update |
| Wikidata | CC0 | Companies with industry, inception, dissolution date, website, owners and investors |
| GitHub organisations (5 study countries) | GitHub API; research use of public, non-personal data, with open-access publication | Software-building organisations; activity dates |
| Disrupt Africa headlines, Jan 2021 – Jul 2024 (cached; no new requests) | See D-022, D-026 | Tech startups, funding events, named investors, closures |
| Ghana funded-startup list (Workstream F step 1) | Per-row sources | Ghanaian funded startups |
| IFC Investment Services Projects (World Bank Finances One, DS00499) | CC BY 4.0 | IFC as funder; STEM-industry investees |

Not used: BII investment database (HTTP 403 to this client); Crunchbase, F6S, AngelList, LinkedIn and similar (terms prohibit automated collection); the excluded news sites in D-022.

## Rules
1. **STEM categories:** Overture categories are mapped to sector groups in `scripts/21_overture_stem_frame.py`. Wikidata industries and IFC industries are mapped by keyword in `scripts/24_build_frame.py`.
2. **Firm filter:** names matching school, public-body, retail and community patterns are dropped. Overture records with confidence below 0.3 and no website are dropped.
3. **One row per firm per country:** Overture branches with the same normalised name (legal suffixes removed) are merged, with a location count. Records from other sources are matched to Overture by fuzzy name within country (token-sort ratio ≥ 92 on normalised names). Unmatched records become new rows.
4. **Funders:** named funders from Disrupt Africa headlines, IFC disclosures and Wikidata investor/owner fields. `funding_record` = yes when any source reports a funding event, even with the funder undisclosed. No record means "no public funding record found in these sources", not "unfunded".
5. **Status:**
   - `folded`: a closure event, a Wikidata dissolution date, or every Overture location permanently closed.
   - `active (evidence)`: an Overture location marked open and updated in 2025-2026, a GitHub organisation updated in 2025-2026, or a website that responds in the liveness check.
   - `unknown`: anything else.

   The evidence behind each status is recorded.
6. **Curated lists:**
   - **Ghana:** every Ghanaian firm in the frame (target ≥ 1,000).
   - **Africa-wide:** the 20,000 firms with the strongest evidence. The score adds points for each source confirming the firm, a website, Overture confidence, a funding record and active status. Every non-Overture firm is included before Overture-only firms are ranked. Country composition is reported.
7. **Quality check:** a random sample of 200 curated firms is hand-coded as STEM firm yes / no / unclear from name, category, website and source. Precision is reported.

## Data dictionary (curated lists)
| Column | Meaning |
|---|---|
| firm_id | F… = Overture-based firm; N… = firm known only from another source |
| firm_name, country (ISO-2; Namibia is "NA", so read CSVs with `keep_default_na=False`), locality, region | Identity and location |
| sector | STEM sector group (category-based, name-based, or the source's own sector) |
| category, selection_basis | Overture category; `category`, `name` (D-032) or `source list` |
| n_locations | Overture places merged into the firm (branches) |
| website, web_status, web_checked | Listed website and the liveness result (live, dead, parked, social, unchecked) |
| sources, n_sources | Sources that list the firm |
| funding_record, funders, funding_details | Any funding event found; named funders; event details with source links |
| status, status_evidence | active (evidence), folded, not operating (regulator), unknown; and the evidence behind it |
| register_status | NCA register entry (Ghana) |
| inception, dissolved, wikidata_id | From Wikidata where matched |
| clinical_lab | Diagnostic or medical lab (kept, flagged) |
| evidence_score, in_africa_20k | Ranking score and membership of the 20,000 |
| overture_ids, source_license | Provenance and licence of the underlying records |

## Status (30 Nov 2026)
Built: Ghana 1,004; Africa-wide 20,000 from 46,439. Precision about 80% excluding unclear (round 3). See `results_report.md` section 7c.

Web-search enrichment of all 1,004 Ghana firms done (D-043): see `results_report.md` section 7e and `coded/stem_firms_ghana_enriched.csv`.
