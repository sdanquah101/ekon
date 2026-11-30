# Workstream I: indicator audit protocol

Fixed on 30 November 2026, before any document was coded. Later changes go in `decisions_log.md`.

## Population and corpus
- **Continental:** African Union strategies that set direction for science, technology, innovation, education, digital technology, AI or gender. They are STISA-2024, STISA-2034, CESA 16-25, CESA 26-35, the AU Strategy for Gender Equality and Women's Empowerment 2018-2028, the Digital Transformation Strategy 2020-2030, the Continental AI Strategy 2024, and the Agenda 2063 Second Ten-Year Implementation Plan.
- **National, for Ghana, Nigeria, Kenya, Rwanda and South Africa:** the latest STI policy, national gender policy, and AI or digital strategy. Ghana's science ministry MTDP 2026-2029 and South Africa's DSTI annual performance plan are added because they carry indicator tables.
- **Donors:** results frameworks of World Bank ACE Impact, PASET-RSIF and the Science Granting Councils Initiative.
- The list is frozen on the date in `clean/indicator_corpus.csv`. Each file is kept unchanged in `raw/indicator_audit/docs` with its URL, retrieval date and SHA-256 hash.

## What counts as an indicator (unit of analysis)
A passage is extracted when it meets all three conditions:

1. **It is measurable.** It names something to be measured, counted, monitored, reported or reached: an entry in a results framework, logframe, KPI or M&E table; a target or baseline; or a phrase of the form "number / percentage / proportion / share / ratio / rate of ...". General aims, strategies and actions with no measure ("promote women in STEM", "mainstream gender") are **not** indicators. They are counted separately as `gender_objectives_no_indicator` per document.
2. **It mentions women, girls or gender.** This includes female, sex-disaggregated, gender parity, gender-responsive, women-led and similar terms.
3. **It relates to STI.** The thing measured concerns science, technology, innovation, research, STEM or TVET education, engineering, ICT or digital technology, AI, or technology entrepreneurship.

A general instruction that "all indicators shall be disaggregated by sex" is one row, coded `disaggregation_clause = yes` and category `presence`. An STI indicator that carries its own sex-disaggregation note is coded by what it measures.

## Categories (guide Section 7, Workstream I)
| Category | Measures | Examples |
|---|---|---|
| presence | Enrolment or share of a population | Girls enrolled in STEM; women graduates; share of women researchers; women trained; scholarships to women; women beneficiaries |
| position | Share of senior posts | Women professors, managers, directors, board or council members, women in decision-making posts |
| authorship | Who leads or creates | Women principal investigators or grant leads; women lead authors; women inventors or patent holders; women founders of technology or innovation firms; technologies or innovations developed by women |
| ownership | Who decides what technical work is done | Women defining research agendas or problems, controlling R&D budgets, or deciding technical direction |
| use | Access to technology as users | Women's internet or mobile access; digital literacy as users; women using digital financial services |

Tie-breaks, applied in this order:
1. Leading or creating a technical output → **authorship**, even when phrased as participation ("women-led innovations supported").
2. Holding a post → **position**. Grant committees and boards are position unless the text says the role sets the agenda or controls the budget; then **ownership**.
3. Training to *build* technology (coding, engineering, research skills) → **presence**. Training to *use* it (basic digital literacy) → **use**.
4. "Women entrepreneurs" with no technology or innovation qualifier fail condition 3 and are not extracted.

## Variables per indicator
`indicator_id, document_id, page, indicator_text` (verbatim, trimmed), `indicator_type` (framework_indicator, target, monitoring_commitment), `disaggregation_clause` (yes, no), `stc_domain` (science, technology, innovation, education, digital, mixed), `category`, `coder`, `notes`.

## Secondary unit: gender-related STI aims (added 30 Nov 2026, after coding STISA-2024 and STISA-2034)
Most continental strategies contain no gender indicator at all, only aims and actions. If only indicators were recorded, "no indicator" would hide what a document aims at. Aims and actions that meet conditions 2 and 3, but not condition 1, are therefore also recorded in `coded/I_objectives_coderA.csv`, one row per distinct statement, using the same categories. An aim that names no role ("reduce gender gaps in AI") is coded `unspecified`. Aims are always reported separately from indicators.

## Procedure
1. `scripts/11_indicator_candidates.py` extracts every line within ±2 lines of a gender term, page by page. This keeps recall high; the coder decides what qualifies.
2. Coder A reads every candidate and records qualifying indicators in `coded/I_indicators_coderA.csv`, with the page for every row.
3. Coder B receives `coded/I_indicators_coderB_blind.csv` (texts without categories), codes category and the three inclusion conditions independently, and kappa is computed with `scripts/09_kappa.py`. If kappa is below 0.70, revise this protocol and recode.
4. Disagreements are settled by discussion and logged.

Coder A for the first pass is Claude, an AI model. The guide requires a second, human coder before the results are final.
