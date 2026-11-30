# Frontier builders study: open-data results (pilot)

30 November 2026. Scripts in `scripts/`, tables in `outputs/tables/`, figures in `outputs/figures/`. Decisions are numbered D-001 to D-014 in `decisions_log.md`.

> **Status: provisional and exploratory.** Gender has not been hand-validated (D-013), and the plan has not been pre-registered (`preregistration_draft.md`). Treat every number below as a pilot estimate.
>
> **Gender is inferred and binary.** It records how a first name is usually gendered (WGND 2.0, threshold 0.90), not how a person identifies. Initials-only names are excluded.

## 1. What was done

| Workstream | Done | Not done, and why |
|---|---|---|
| A Authorship gradient | 7 countries (GH, NG, KE, RW, ZA; comparators PT, CL), 2010-2025, 15 fields, 839,877 papers after exclusions, 4.56 million author-paper rows | — |
| B Frontier | Two definitions: top 10% of a within-field, within-year citation percentile; Nature Index + CORE A* venues | SciSciNet novelty scores (D-008). Citation impact is **not** novelty |
| C Inventors | — | PatentsView needs a USPTO API key (D-012) |
| D AI authorship | Light: OpenAlex "Artificial Intelligence" subfield vs rest of computer science | Venue-based ML and African-meeting dataset (D-014) |
| E Baselines | UNESCO UIS and World Bank series for all 7 countries | Kenya and Nigeria have no STEM-graduate series; Ghana has researcher shares for 2010 and 2015 only |
| I Indicator audit (Q6) | 32 documents coded by coder A (Claude): 8 continental, 18 national, 6 donor; 44 indicators and targets, 13 baseline statistics, 91 aims | Second human coder and kappa; Nigeria's STI policy and Ghana's 2024-2030 STI policy not retrievable |
| F, G, H, J, K Constructed data, survey, programme records | Codebook values and blank coding sheets (`coded/templates/`), kappa script | Need human coders, ethics approval and fieldwork |
| Gender validation | 300-name samples per African country drawn | Hand-checking against public self-description |

So this pilot speaks to **Q1, Q2, Q4 and Q6**. Q3, Q5 and Q7 need the constructed datasets.

## 2. Data quality first

Share of author rows coded "unknown" (guide limit: about 20%).

| Country | Local authors | Foreign co-authors |
|---|---|---|
| Ghana | 13% | 23% |
| Nigeria | **38%** | 33% |
| Kenya | 19% | 21% |
| Rwanda | **27%** | 23% |
| South Africa | **27%** | 25% |
| Portugal | 10% | 21% |
| Chile | 12% | 29% |

- **Nigeria's results are flagged unreliable.** 15% of Nigerian local authors appear with initials only, and many Yoruba, Igbo and Hausa names are missing from WGND or are unisex. The unknown bounds for Nigeria run from 15% to 52% women among all authors.
- Rwanda and South Africa also exceed 20% for local authors. Rwanda is small enough to hand-code its unknowns (about 2,700 local author rows).
- WGND's country-specific file covers only about 1,500 names for each African study country. Most assignments therefore come from its language-expansion and global no-conflict files (D-004). Re-running with country-specific matches only gives the same direction for every result (`rob_country_specific_names_only.csv`).
- The 0.80 and 0.95 thresholds change shares by less than 0.2 points. That is not reassurance: the fallback files give probabilities of exactly 0 or 1, so the threshold barely bites. Only the hand-validation can show how accurate the coding is.

## 3. Q1: Does women's share fall from participation to leadership?

Women's share by step, all fields, 2010-2025 (`q1_gradient_country.csv`). Builder ratio in brackets: share at the step ÷ share of all authors.

| Country | All authors | First authors | Last (senior) authors | Corresponding |
|---|---|---|---|---|
| Ghana | 22.0% | 19.6% (0.89) | 18.0% (0.82) | 16.9% (0.77) |
| Nigeria ⚠ | 24.4% | 23.2% (0.95) | 22.5% (0.92) | 20.5% (0.84) |
| Kenya | 30.1% | 33.6% (1.12) | 23.7% (0.79) | 29.8% (0.99) |
| Rwanda | 28.3% | 27.7% (0.98) | 23.4% (0.83) | 24.5% (0.87) |
| South Africa | 29.0% | 33.6% (1.16) | 24.3% (0.84) | 27.5% (0.95) |
| Portugal | 36.5% | 44.7% (1.22) | 33.2% (0.91) | 38.3% (1.05) |
| Chile | 26.9% | 35.0% (1.30) | 25.0% (0.93) | 23.8% (0.89) |

Every share has a 95% interval narrower than ±1 point, except Rwanda (about ±1.7 points).

**Findings**

1. **The senior step falls everywhere.** Women's share of last authorship is below their share of all authorship in all seven countries, in every field group, under both alphabetical rules, with local authors only, and with country-specific names only. Adjusted odds of being last author for women vs men (field, year, team size, career-age proxy and institution controls; `q1_q2_logit_lead.csv`) range from 0.72 (Chile) and 0.76 (Portugal) through 0.79-0.84 (Kenya, Rwanda, South Africa) to 0.93-0.94 (Nigeria, Ghana). All are below 1 at p < 0.01. Pooled across the five African countries: 0.85 (95% CI 0.84-0.87).
2. **The first-author step does not fall, except in Ghana and Nigeria.** Women are over-represented as first authors in Kenya, South Africa, Portugal and Chile (adjusted odds 1.19-1.43). This is the familiar pattern of women clustered in junior lead-author positions. **This cuts against the hypothesis as written** ("share declines at each step"): the gradient is not monotonic. It falls at the senior and corresponding steps, not at the first step. Under the guide's own definition, "builder = first or senior author", the answer depends on which position is taken as leadership.
3. **Ghana is the one country with a clean monotonic decline** (22.0 → 19.6 → 18.0 → 16.9%) and the lowest participation. Among local Ghanaian authors only, the shares are 17.0%, 16.7%, 15.4% and 13.2%.
4. **Field groups** (`fig1_builder_gradient_by_field.png`): women's shares are lowest in engineering and computer science in every country (Ghana: 14% of engineering authors, 18% in computer science). The fall from first to last author is steepest in the life and physical sciences, where women's participation is highest.
5. **Teams** (`q1_team_measures.csv`): all-women teams are rare everywhere: 0.7-1.4% of fully coded multi-author papers in Ghana and 0.9-8.1% elsewhere. The share of papers with any woman on the team is far above the share with a woman as lead author. For example, in Ghanaian engineering 37% of papers have a woman on the team but 14% have a woman as first author.
6. **Trend** (`q1_gradient_country_year.csv`): the senior-author ratio is broadly flat from 2010 to 2025 in Ghana (0.81 → 0.88), Nigeria, South Africa and Chile, and rises in Kenya (0.67 → 0.82) and Portugal (0.88 → 0.97).

**Local vs foreign authors.** Restricting to authors affiliated in the country lowers Ghana's and Rwanda's shares by 4-5 points at every step, because foreign co-authors on those papers include more women than the local authors do. The senior-author ratio stays below 1 (`rob_local_only_country.csv`).

## 4. Q2: Is the gap larger at the frontier?

Local authors, score frontier (top 10% within country × field × year; `q2_frontier_country_local.csv`).

| Country | First authors outside → inside the frontier | Last authors outside → inside the frontier |
|---|---|---|
| Ghana | 16.9 → 13.7% | 15.4 → 15.7% |
| Nigeria ⚠ | 23.2 → 20.8% | 23.4 → 21.6% |
| Kenya | 32.7 → 25.8% | 23.1 → 23.0% |
| Rwanda | 23.8 → 22.5% | 20.0 → 17.9% (small n) |
| South Africa | 33.8 → 30.2% | 25.0 → 21.5% |
| Portugal | 47.4 → 45.0% | 36.6 → 32.6% |
| Chile | 33.8 → 34.2% | 24.9 → 22.7% |

**Findings**

1. **The direction supports the hypothesis, but the effect is modest.** Among local authors, women hold a smaller share of lead or senior positions on top-decile papers in 6 of 7 countries for first authors and 5 of 7 for last authors. The gaps are mostly 2-7 points. Women's share of all local authors is also lower on frontier papers, by 0.1 (Ghana) to 2.8 (Portugal) points.
2. **The drop sits in the top decile only** (`fig3_frontier_deciles.png`). Across deciles 1-9 the shares are flat; they fall at decile 10, most clearly in Portugal, South Africa, Kenya and Chile. This is a "top-of-the-distribution" effect, not a steady gradient with impact.
3. **Adjusted interaction** (`q1_q2_logit_lead.csv`, all authors): the female × frontier term for last authorship is below 1 and significant in Nigeria (0.92), South Africa (0.94), Portugal (0.92) and Chile (0.91). It is not significant in Ghana, Kenya or Rwanda. For first authorship it is significantly below 1 in Kenya (0.79), South Africa, Portugal and the African pool (0.89).
4. **The venue definition behaves differently in Africa.** With all authors counted, Ghanaian and Kenyan women's shares are *higher* on Nature Index and CORE A* papers. Those papers are mostly international collaborations. With local authors only, Ghana's venue-frontier counts are too small to read (84 first authors, 73 last authors). The venue list is also thin for engineering and computer science. Treat the venue results as unreliable for African countries.
5. **Caveat:** citation rank measures visibility and network position as well as novelty. If women's papers are cited less for the same work, this definition builds the gap into the frontier. A novelty score (SciSciNet or similar) is still needed before Q2 can be answered as posed.

## 5. Q4: Do headcount figures predict women's share of builders?

The guide calls this "the direct test of numbers versus impact". **The results cut against the hypothesis, and per the guide the paper should say so.**

1. **Within the publication data, participation predicts builder share almost perfectly.** Across 83 country × field cells (2015-2025, local authors, cells with at least 30 first and last authors), the correlation between women's share of all authors and their share of first authors is r = 0.97; for last authors it is r = 0.96 (`q4_correlations.csv`, right panel of `fig4_participation_vs_builders.png`). The slope for last authors is 0.84: each extra point of participation brings about 0.84 points of senior authorship. That is a consistent discount, not a disconnection. With country and year fixed effects, the within-country slope for last authors is 0.42 (SE 0.09).
   *Caveat:* both sides come from the same name coding, so a shared coding error inflates this correlation.
2. **Against independent UNESCO figures the link is weaker.** Women's share of researchers (latest year) correlates with women's share of local first authors at r = 0.77 (p = 0.04) and with last authors at r = 0.59 (p = 0.16; Spearman 0.82), with n = 7 countries. In the country-year panel with fixed effects, the UNESCO share does not predict first-author share (0.17 points per point, p = 0.53, 51 country-years). The outliers are informative: **Kenya and South Africa report 45-48% women researchers but only 23-25% of senior authors** (fig. 4, middle panel). The STEM-graduate series does not predict builder share (r ≈ 0.4, n = 5).
3. **Decomposition, 2010-12 to 2023-25** (`q4_decomposition.csv`): where women's first-author share grew, almost all of the growth came from higher participation, not better access to lead roles.
   - Ghana: +2.6 points, of which +2.4 from participation.
   - Kenya: +7.3, of which +6.1.
   - South Africa: +4.2, of which +4.1.
   - Chile: +3.8, of which +3.5.
   - In Portugal, participation rose while access fell, leaving the first-author share flat.
   - Rwanda's early-period numbers are too small to read.

**Reading for the paper.** Numbers matter: where women are a larger share of authors, they are a larger share of lead and senior authors, almost one for one. This matches the systematic review's finding that builders come from the same pool. But there is a persistent discount at the senior step (about 0.8-0.9 of presence) that more numbers have not closed over 15 years. National researcher headcounts can also be well above the share of women leading publishable technical work (Kenya, South Africa). Both points should be reported, with equal weight.

## 6. Q6: What do African policies and programmes measure?

Protocol: `indicator_audit_protocol.md`. Corpus: `clean/indicator_corpus.csv`. Codes: `coded/I_indicators_coderA.csv` and `coded/I_objectives_coderA.csv`. Tables: `q6_*.csv`. Figure: `fig5_indicator_audit.png`.

> **One coder so far.** Every row was coded by Claude as coder A. The guide requires a second, human coder and kappa ≥ 0.70 before these counts are final (`indicator_audit_coderB_instructions.md`). Every quote has been checked word for word against its source.

The audit covers 32 documents adopted or current as of 30 November 2026:
- **Continental (8):** African Union STI, education, gender, digital and AI strategies, and the Agenda 2063 ten-year plan.
- **National (18):** STI, gender and AI policies of Ghana, Nigeria, Kenya, Rwanda and South Africa, plus Ghana's science-ministry plan and South Africa's DSTI performance plan.
- **Donor (6):** results frameworks of World Bank ACE Impact (two projects), PASET-RSIF, the SGCI phase 2 logframe, and the AU-EU Innovation Agenda.

| Category | Indicators and targets | Aims and actions |
|---|---|---|
| Presence (enrolment, share of researchers, training) | 30 | 49 |
| Position (senior posts) | 3 | 6 |
| Authorship (who leads or creates) | 5 | 8 |
| Ownership (who decides) | 1 | 2 |
| Use (access to technology) | 1 | 21 |
| Unspecified (no role named) | 4 | 5 |
| **Total** | **44** | **91** |

**Findings**

1. **The hypothesis is largely supported, but not in its strict form.** Indicators overwhelmingly count presence: 30 of 44 (68%). Position appears 3 times, all as numbers of women in senior or pre-professoriate roles.
2. **Authorship is measured, but only in a few places.** All five authorship indicators sit in South Africa or donor research programmes:
   - **South Africa's DSTI performance plan:** "Number of researchers awarded research grants", with a 41% women target, and "Number of black female emerging researchers awarded research grants".
   - **South Africa's decadal plan:** "Number of technology firms owned by the youth, women and people with disabilities".
   - **SGCI:** councils showing "increased leadership roles for women ... in research teams". Its reported progress counts councils funding projects led by women principal investigators.
   - **PASET-RSIF:** papers with "female authors or co-authors". This counts any woman on the paper, not women lead authors.

   None of the continental strategies, and none of the Ghanaian, Nigerian, Kenyan or Rwandan national documents, carries an authorship indicator. Under the guide's own test ("indicators that already measure authorship"), South Africa partly refutes the hypothesis and should be reported as the counter-example.
3. **Ownership is essentially unmeasured.** The single ownership indicator is borderline: DSTI's 20% "black female" target for venture capital firms supported, coded ownership because those firms decide which innovations get funded. Two aims mention women in STI "decision making and planning", both in Kenya's draft STI policy, with no indicator.
4. **Continental strategies set aims, not measures.** None of the eight AU documents has an adopted gender indicator for STI. The only two are tentative data suggestions in CESA 26-35 (tertiary enrolment by gender; maths proficiency by gender). STISA-2034 has ten gender aims, including that women should "lead scientific and technological advancements", but its implementation plan, where any indicators would sit, could not be retrieved.
5. **Gaps and silences.** Four documents say nothing about women in STI:
   - STISA-2024
   - Ghana's science-ministry plan 2026-2029, which has a results framework but no gender STI item
   - Rwanda's national AI policy
   - South Africa's AI policy framework

   Ghana's and Kenya's STI policies report baseline figures (Ghana: women are 1,452 of 5,573 public researchers; Kenya: 8% of registered engineers are women) but set no targets.
6. **Targets, where they exist, are presence targets:**
   - Nigeria: "50/50 ratio of female/male in STEM education by 2030"
   - Ghana: 40% women in AI fellowships and training
   - Nigeria: 50% women among those trained in AI skills
   - South Africa: 50% women in research by 2030; 55% of PhD bursaries
   - ACE Impact: pays more per woman student enrolled

**Limits.** One coder; the extraction keeps text within two lines of a gender term, so items phrased without one are missed. Nigeria's STI policy and Ghana's 2024-2030 STI policy could not be read, and several files come from mirrors (`indicator_corpus.csv`). Counting statements treats a passing aim and a funded programme alike.

## 7. AI (Workstream D, light version)

Among local authors, women's share in AI vs other computer science (`d_ai_vs_cs_local.csv`):

- Ghana: 17.8% vs 13.0%
- Kenya: 18.0% vs 23.1%
- Nigeria: 25.1% vs 23.3%
- South Africa: 28.1% vs 27.2%
- Rwanda: 22% vs 26%, with 109 AI author rows

There is no consistent AI penalty relative to the rest of computer science. Position steps for AI are small, and are excluded in South Africa, Portugal and Chile where computer science author lists are alphabetical.

## 7b. Workstream F step 1: funded-startup lists (firms only)

Protocol: `startup_list_protocol.md`. Lists: `coded/F_firms_ghana.csv` and `coded/F_firms_africa.csv`. No founder or personal data has been collected. Founder coding (F steps 2-3) waits on the data-protection and ethics steps.

| List | Period | Threshold | Rounds | Firms | Main source |
|---|---|---|---|---|---|
| Ghana | Jan 2021 – Oct 2026 | ≥ US$100k | 80 (66 technology-based, in the analysis list) | 45 in the analysis list | Press and news search; 15 rounds also confirmed by Disrupt Africa headlines |
| Africa-wide | Jan 2023 – Jul 2024 | ≥ US$1m | 133 | 125 | Disrupt Africa headlines |

- **Ghana:** analysis-list rounds by year are 2021: 9, 2022: 11, 2023: 12, 2024: 15, 2025: 11, 2026: 8. 39 of 80 rows have a second, independent confirmation. The other rows, mostly from The Innovation Spark, need a human check (D-025).
- **Africa-wide:** Nigeria 34, Egypt 30, South Africa 29, Kenya 16, DR Congo 3, and 21 rounds in 11 other countries. Collection had to stop at July 2024 because the source began refusing requests (D-026). The planned 2024-2026 window is therefore not covered, and all rows are coded from headlines.
- **Coverage:** a single news source misses rounds. Request access to Africa: The Big Deal's database, as the guide suggests (F7), to measure coverage and extend the period.

## 7c. STEM firm frame: Ghana (1,004 firms) and Africa-wide (20,000 firms)

At the user's request (D-028), Workstream F was widened from funded startups to all firms in the STEM space, with their funders where public and whether they still operate. Protocol: `stem_firm_frame_protocol.md`. Decisions: D-028 to D-041.

**Files**
- `coded/stem_firms_ghana.csv`: every Ghanaian firm in the frame (1,004).
- `coded/stem_firms_africa_20k.csv`: the 20,000 African firms with the strongest evidence, from a frame of 46,439 firms in 56 countries and territories.
- `coded/stem_firm_funders.csv`: one row per firm and named funder.
- Precision checks: `coded/stem_frame_qa_round*.csv` and `outputs/tables/stem_frame_precision.csv`.
- No founder, employee, email or phone data is held.

**Sources**
- Overture Maps places, open licence. This is the main source.
- Wikidata, CC0.
- Ghana's telecoms regulator (NCA) registers: authorised internet providers Q2 2025, with operating status, and value-added service providers 2016-17.
- Disrupt Africa headlines, 2021 – Jul 2024.
- The Ghana funded-startup list.
- IFC project disclosures, CC BY 4.0.
- Proparco open data.

GitHub, OpenStreetMap and BII could not be used from this session (D-031, D-035).

| | Ghana | Africa-wide 20,000 |
|---|---|---|
| Firms | 1,004 | 20,000 (top countries: ZA 5,666, NG 2,849, EG 2,348, KE 1,508, MA 767, ZW 750, TN 747, GH 713) |
| Largest sectors | software/IT 350, engineering 138, telecoms 147, hardware 76, energy 69, labs 58 | software/IT 5,259, engineering 3,174, technical manufacturing 3,009, energy 2,039, hardware 1,752, telecoms 1,719 |
| Status: active (evidence) | 482 | 13,645 |
| Status: folded | 0 | 19 |
| Status: not operating (regulator) | 34 | 34 |
| Status: unknown | 488 | 6,302 |
| Website dead or parked (in "unknown"; possible closure) | 143 | 4,466 |
| Any funding record | 71 | 890 |
| Named funder | 13 | 291 |

**Precision.** An independent hand check of 120 firms puts precision at about 80% (95% CI 69-87%) among firms whose status as a STEM firm could be judged. About a third of sampled firms could not be judged from name, category and website alone; these are mostly small IT and engineering outfits. Two earlier rounds (200 firms each) found the systematic errors that were fixed (D-039, D-040). Before founder coding, the "unclear" firms need a quick human check of each firm's website.

**Limits**
1. **Funders are known for few firms.** The open sources name funders for 291 of the 20,000, mostly IFC and Proparco, which back larger firms. Startup investors appear only where a 2021-24 headline named them. "No funding record" means none was found in these sources, not that the firm is unfunded. Access to Africa: The Big Deal or Briter data would change this most.
2. **Status is mostly a website signal.** "Active" means the website answered on 30 Nov 2026, Overture's source marks the firm open, or the regulator lists it as operational. "Folded" needs a reported closure or a Wikidata dissolution date. A dead website is recorded as weak evidence, not as closure.
3. **Coverage follows Overture.** South Africa makes up 28% of the 20,000, and small countries are thin. Map-listed firms skew towards those with a public, physical presence.
4. **One coder.** All precision coding is by Claude; a second human coder should recode a sample.

## 7d. Ghana web-search enrichment: pilot (100 firms)

Protocol: `websearch_pilot_protocol.md`. Random sample of 100 firms from the Ghana list (seed 31), researched in four parallel batches. Results: `coded/websearch_pilot/results.csv`. Yield: `outputs/tables/websearch_pilot_yield.csv`. Spot-check: `outputs/tables/websearch_pilot_spotcheck.csv`.

| Measure | Result |
|---|---|
| Firm found on the web | 55 of 100. The other 45 have no web trace beyond the map listing |
| What the firm does, from a source | 55 |
| STEM classification settled | 49: 41 yes, 8 no (retailers, a fuel marketer, a pharma wholesaler, an association, a trainer). Among confirmed firms, 41 of 49 = 84% are STEM firms |
| Funders found | 5. None were in the frame before, but the yield is very low |
| Dated status evidence | 47 |
| Status | 43 active or likely active, 7 closed or likely closed, 50 unknown |
| Founding year | 17 |
| Cost | 1.7 searches and 1.3 pages read per firm, plus failed fetches. About 7 minutes per 25 firms per researcher |
| Projection for all 1,004 | About 1,750 searches and 1,300 page reads; about 75 minutes with four researchers in parallel |

**Status before versus after.**
- Of the 47 sampled firms the frame called "active (evidence)", 32 were confirmed active or likely active, 2 look closed, and 13 stayed unknown.
- Of the 50 "unknown" firms, 11 became active, 3 likely closed, and 36 stayed unknown.

**Evidence checks.**
- No row cites an excluded source.
- A second-reader check of 20 cited URLs found the firm on 14 pages. The other 6 are technical: a blocked page, regulator PDFs and an FDA register list that a simple text match can't read, a malformed URL, and a spacing variant of a name. No fabricated evidence was found.

**Reading.**
- Web search is worth it for **classification and status**: it settles what a firm does for most firms that have any web presence, and gives dated status evidence for about half.
- It is **not** an efficient way to find **funders**: 5 in 100, because most of these firms are small, unfunded service firms.
- Nearly half the Ghana list has no web footprint. These firms should be flagged as low-evidence rather than dropped, since a map listing is still evidence of a place of business.
- The four researchers treated website copyright years differently. One coded them "likely active"; the others did not. A full run needs that rule fixed in advance: copyright year alone = "likely active", and never "active".

## 7e. Ghana web-search enrichment: full run (all 1,004 firms)

Rules as in the pilot (`coded/websearch_full/INSTRUCTIONS.md`), with the copyright rule fixed in advance and a per-batch search budget. Combined and harmonised by `scripts/29_websearch_combine.py` (D-043). Outputs:
- `coded/websearch_full/results_all.csv`: one row per firm, with raw and harmonised codes.
- `coded/stem_firms_ghana_enriched.csv`: the Ghana list plus `ws_*` columns, `funders_all`, `funding_any`, `status_final` and `stem_final`.
- `outputs/tables/websearch_full_yield.csv`, `websearch_full_status_change.csv`, `websearch_full_funded_firms.csv` and `websearch_full_spotcheck.csv`.

| Measure | Result |
|---|---|
| Firm found on the web | 576 of 1,004 (57%), plus 7 ambiguous. 421 have no web trace that names them in Ghana |
| Found, by how the firm entered the frame | Source lists (funded-startup list, IFC, Wikidata, NCA registers): 159 of 180 (88%). Overture category: 372 of 695 (54%). Overture name rule: 45 of 129 (35%) |
| STEM classification among found firms | 423 yes, 80 no, 73 unclear: 84% of settled cases are STEM firms, matching the frame's QA precision (about 80%) |
| Funding | 85 firms with a funding event found by web search, 20 of them new to the frame. With the frame's own records, 91 firms (9%) have any funding record; IFC (12 firms) and FMO (4) are the most frequent named funders |
| Dated status evidence | 342 firms |
| Founding year | 137 firms |
| Final status (all 1,004) | 195 active, 371 likely active, 187 likely closed, 5 closed, 246 unknown |
| Final status (576 found firms) | 195 active, 294 likely active, 53 likely closed, 5 closed, 29 unknown |
| Cost | 989 web searches and about 1,340 page reads (pilot included), in five waves |

**Status before versus after.**
- Of the 482 firms the frame called "active (evidence)" (a live website or recent map update), web search confirmed 124 as active on dated 2025-26 evidence, left 340 as likely active, and found 18 likely closed.
- Of the 488 "unknown" firms, 71 became active, 31 likely active, 135 likely closed and 5 closed; 246 stay unknown.
- All 34 firms the telecoms regulator lists as not operating stay likely closed.
- Closures found: Dash (2023 shutdown), Redbird, Float, BusyInternet and Tigo Ghana (merged into AirtelTigo). Zeepay's e-money licence was revoked in July 2026; it is coded likely closed, not closed.

**Evidence checks.**
- The search cap ran out in the first wave, and some researchers coded unsearched firms "no". Those firms were recoded "not searched" and re-run (48 firms in two re-run batches). In the final file every firm has at least one search.
- Harmonisation changed 64 codes (D-043): 50 unknown → likely closed (dead or parked site, no activity since 2023), 10 active → likely active (dates from upload folders only), 1 likely closed → unknown (dead Google business.site page), plus 3 manual overrides.
- A second-reader check of 40 random cited URLs from found firms (seed 11) fetched all 40 and found the firm's name on all 40.
- 19 pairs of possible duplicate firms are flagged for review (D-044), for example SMSGH and Hubtel, Vodafone and Telecel, and AppsNmobile listed twice. The list size of 1,004 will fall slightly once they are resolved.

**Reading.**
- The frame is sound where it rests on curated sources (88% found) and weakest for firms included only because their name looks technical (35% found).
- Most Ghanaian STEM firms in the frame are small service firms with no public funding: only about 1 in 11 has any funding record. Funded firms are concentrated among the source-list startups and the large IFC-financed companies.
- About a fifth of the list (187 firms) looks closed or dormant: a dead site with no activity since 2023, or the regulator lists them as not operating. Survival analysis should treat "likely closed" as a signal, not a confirmed exit.
- Codes rest on single researchers. Judgement calls (mixed-activity firms, distributors, clinics) are recorded in `notes`, and a second coder on a sample would be needed before these codes are used as outcomes.

## 8. Limits to state (guide Section 11, plus this pilot)

- Gender is inferred and binary. Error rates are unknown until validation and are likely higher for African names. Nigeria fails the 20% coverage rule.
- Position is a proxy for leadership. First-author conventions differ by field and country: computer science in Chile, South Africa and Portugal, and mathematics and physics in most countries, list authors alphabetically and were excluded from position steps.
- Publications under-count African technical building. Patents were not analysed.
- Citation percentile is a proxy for frontier work, not novelty. The venue list is current-year and thin for engineering and computing.
- The career-age control is a proxy, left-censored at 2010.
- OpenAlex is a live index; the extraction date is in `download_log.md`.
- Description is not cause.

## 9. Next steps, in the guide's order

1. **Hand-check the gender samples** (`coded/gender_validation_*.csv`, 300 per African country), then run `08_validation_accuracy.py`. Stop and revise if accuracy for women is below about 90%. For Nigeria, also hand-code a sample of unknowns, or use a name source built for Nigerian names.
2. **Deposit the pre-registration**, then re-run 01-06 as the confirmatory analysis.
3. **Get a USPTO Open Data Portal key** for Workstream C. Register on Lens.org for African patent filings.
4. **Indicator audit (I):** a second coder follows `indicator_audit_coderB_instructions.md`, then compute kappa. **Workstream F for Ghana:** the template is ready, and it needs two coders and kappa ≥ 0.70.
5. **For Q2**, add a novelty or disruption score before writing up the frontier result.
