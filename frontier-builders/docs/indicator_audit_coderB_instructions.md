# Workstream I: instructions for coder B

You are the second, independent coder. Do not open `coded/I_indicators_coderA.csv` or `coded/I_objectives_coderA.csv` until you have finished.

1. Read `docs/indicator_audit_protocol.md` in full.
2. Open `coded/I_indicators_coderB_blind.csv` (57 rows) and `coded/I_objectives_coderB_blind.csv` (91 rows). Rows are shuffled. Each gives the document, page and the extracted text. Source PDFs are in `raw/indicator_audit/docs/` (re-download from `clean/indicator_corpus.csv` if needed).
3. For each indicator row fill: `meets_measurable`, `meets_gender`, `meets_sti` (yes/no), `indicator_type` (framework_indicator, target, monitoring_commitment, suggested_indicator, baseline_statistic), `category`, `secondary_category`, `notes`. For each aim row fill `meets_gender`, `meets_sti`, `category`, `secondary_category`, `notes`.
4. Read the page around each passage, not only the extract.
5. Save as `coded/I_indicators_coderB.csv` and `coded/I_objectives_coderB.csv`, then run:

```bash
python -I scripts/09_kappa.py coded/I_indicators_coderA.csv coded/I_indicators_coderB.csv indicator_id
```

```bash
python -I scripts/09_kappa.py coded/I_objectives_coderA.csv coded/I_objectives_coderB.csv objective_id
```

If kappa for `category` is below 0.70, revise the protocol, recode, and log the change in `decisions_log.md`.

Coder A did not search for passages that the extraction step (`11_indicator_candidates.py`, gender terms ±2 lines) missed. As a recall check, also skim the results frameworks and indicator tables of these documents for gender items not in the sheets:

- `ZA_sti_decadal_plan_2022`
- `ZA_dsti_app_2026_27`
- `GH_mesti_mtdp_2026-2029`
- `DONOR_WB_ACE_Impact_PAD_2019`
- `DONOR_WB_RSIF_PAD_2018`
