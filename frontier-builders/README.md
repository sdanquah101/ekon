# Frontier builders study: data and analysis

Data extraction and analysis for the frontier builders study (guide dated 30 Nov 2026). It tests whether women's share falls as work moves closer to building and leading technology, and whether that holds in Africa.

Results so far: [`docs/results_report.md`](docs/results_report.md). All results are **provisional**: gender assignment has not yet been hand-validated (guide 5.2 step 5), and the plan has not yet been pre-registered.

## Folders (guide 5.1)

| Folder | Contents | In git? |
|---|---|---|
| `raw/` | Downloads, never edited: OpenAlex extracts, WGND 2.0, UIS/World Bank JSON, venue lists | No (large; holds first names) |
| `coded/` | Hand-coding sheets. `templates/` holds blank sheets for Workstreams F, G, H, I, K | Templates yes; validation sheets with names no |
| `clean/` | Analysis files: baselines, venue lists, alphabetical check, sample summary | Small files yes; author-level parquet no |
| `scripts/` | Every transformation, numbered in run order | Yes |
| `docs/` | Codebook, decisions log, download log, pre-registration draft, results report | Yes |
| `outputs/` | Aggregate tables (`tables/`) and figures (`figures/`) | Yes |

## Run order

```bash
pip install pandas pyarrow requests duckdb statsmodels scipy matplotlib scikit-learn
python -I scripts/01_extract_openalex.py GH   # repeat for NG KE RW ZA PT CL
python -I scripts/02_gender_lookup.py         # needs WGND 2.0 files in raw/wgnd
python -I scripts/03_participation_baselines.py
python -I scripts/04_venue_lists.py
python -I scripts/05_build_analysis_file.py
python -I scripts/06_analysis.py
python -I scripts/06b_q2_local.py           # Q2 for local authors only
python -I scripts/07_validation_sample.py     # then hand-check coded/gender_validation_*.csv
python -I scripts/08_validation_accuracy.py
python -I scripts/10_figures.py
python -I scripts/11_indicator_candidates.py  # Workstream I: candidate passages from raw/indicator_audit/docs
python -I scripts/12_verify_quotes.py        # check coded quotes are verbatim
python -I scripts/13_indicator_tabulate.py   # Q6 tables, figure 5, blind sheets for coder B
python -I scripts/14_startup_archive.py 2021-01 2024-07 --cache-only  # Disrupt Africa headlines (fetches pages if not cached)
python -I scripts/17_startup_screen.py       # screen headlines for funding events
python -I scripts/18_startup_lists.py        # coded Ghana and Africa-wide firm lists
python -I scripts/19_overture_africa.py      # STEM firm frame: Overture places for Africa
python -I scripts/20_wikidata_firms.py       # Wikidata businesses
python -I scripts/21_overture_stem_frame.py  # STEM filter and branch merge
python -I scripts/23_da_events.py            # funding and closure events from cached headlines
python -I scripts/25_ghana_registers.py      # NCA registers
python -I scripts/24_build_frame.py          # merge, funders, status, curated lists
python -I scripts/26_website_status.py       # website liveness, then rerun 24
python -I scripts/27_frame_qa_sample.py draw # precision sample (QA_SEED, QA_N, QA_FILE)
python -I scripts/28_websearch_pilot.py      # web-search pilot: combine, yield, spot-check
python -I scripts/29_websearch_combine.py    # web-search full run: combine, harmonise, merge into Ghana list
python -I scripts/30_websearch_spotcheck.py  # second-reader check of 40 cited URLs
```

WGND 2.0 files come from Harvard Dataverse (doi:10.7910/DVN/MSEGSJ): `name-gender-code`, `name-gender-code_langexp`, `name-gender_nocode`, `code-langcode`, saved as CSV under `raw/wgnd/`.

`scripts/09_kappa.py` computes Cohen's kappa between two coders' sheets for any hand-coded dataset.

## Status by workstream

| Workstream | Status |
|---|---|
| A Authorship gradient (OpenAlex) | Done for 7 countries |
| B Frontier work | Done with a citation-percentile proxy and a venue list; SciSciNet novelty not used (D-008) |
| C Inventors (PatentsView) | Blocked: needs a USPTO Open Data Portal API key (D-012) |
| D AI authorship | Light version only (AI subfield vs rest of computer science) (D-014) |
| E Participation baselines | Done; large gaps for Kenya and Nigeria |
| I Indicator audit | Coded by coder A for 32 documents; second human coder pending |
| F step 1 Funded-startup lists | Ghana 2021-2026 and Africa-wide Jan 2023 – Jul 2024 built (firms only); founder coding not started |
| STEM firm frame | Ghana 1,004 firms; Africa-wide 20,000 of 46,439; funders and status where public; precision about 80% (D-028 to D-041) |
| Ghana web-search enrichment | All 1,004 firms researched: 576 found, 91 with a funding record, dated status for 342; 19 possible duplicates to review (D-042 to D-045) |
| F (steps 2-7), G, H, J, K Constructed datasets, survey, programme records | Templates and codebook only; need human coders, ethics approval and fieldwork |
| Gender validation | Samples drawn; hand-checking not done (D-013) |

## Personal data

Names of real people are kept only in `raw/` and `coded/gender_validation_*.csv`, both outside git. Analysis files use OpenAlex IDs; outputs are aggregates only. Ghana's Data Protection Act applies to public personal data: record the lawful basis and a retention period before further collection.
