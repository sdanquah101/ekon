# Codebook: frontier builders study

Fixed on 30 November 2026, before the main analysis. Every later change goes in `decisions_log.md` with its date and reason.

## 1. Definitions (guide Section 3)

| Term | Working definition | Operational rule |
|---|---|---|
| Builder | A person who leads the technical creation of a research result, invention or product | First or senior author; first-named inventor; founder with a technical role; maintainer of a code repository |
| Technical role | A role whose main work is engineering, research or product development | Titles such as chief technology officer, engineer, scientist, developer, head of research. Exclude sales, marketing, human resources, finance, communications and general operations |
| Technical background | Training or prior work in a technical field | A degree in engineering, computing, mathematics or a natural science, or at least two years in a technical role |
| Frontier work | Work that extends what is technically possible in its field | Top decile of a novelty or disruption score within field and year; or publication at a named list of leading venues; or a patent in a named list of technology classes |
| Non-technical route | Reaching a leadership title without a technical role or background | Leader coded "no" on both technical role and technical background |
| Problem ownership | Authority over what problem is worked on and how | Three items: who defined the problem, who controls the budget, who decides direction |
| Agenda-setting position | A role that decides what work is funded, published or standardised | Editor, programme chair, grant lead, committee member, academy fellow |

Rules that apply to every definition:

1. The frontier is defined relative to a field.
2. Mixed teams are reported three ways: any woman on the team, woman in the lead position, all-women teams.
3. "Unknown" is its own category. Never guess a role, a background or a gender.

## 2. Open-data variables: `clean/authorships.parquet`

One row per author per paper per study country. A paper with authors in two study countries appears once in each country's data.

| Variable | Allowed values | Notes |
|---|---|---|
| country | GH, NG, KE, RW, ZA, PT, CL | Study country whose affiliation brought the paper into the sample |
| africa | true/false | GH, NG, KE, RW, ZA |
| work_id | OpenAlex work ID | |
| year | 2010-2025 | Publication year |
| type | article, conference-paper | |
| field_id, field | OpenAlex field (15 fields) | From the work's primary topic |
| field_group | Computer science (17); Engineering (15, 21, 22, 25); Physical sciences (16, 19, 23, 26, 31); Life sciences (11, 13, 24, 28, 30) | Life sciences is the comparison group |
| subfield | OpenAlex subfield | |
| ai_subfield | true/false | Subfield "Artificial Intelligence" |
| source_id, source_name | OpenAlex source | Journal or proceedings |
| cited_by_count | integer ≥ 0 | |
| cnp | 0-1 | OpenAlex citation-normalised percentile (field, year and type normalised against all of OpenAlex) |
| cnp_rank | 0-1 | Percentile rank of `cnp` within study country × field × year |
| cnp_decile | 1-10 | Decile of `cnp_rank` |
| frontier_score | true/false | Main score frontier: `cnp_rank` > 0.90, i.e. top 10% within field and year |
| frontier_global | true/false | OpenAlex `is_in_top_10_percent` (global within-field top 10%) |
| frontier_venue | true/false | Published in a Nature Index journal or a CORE 2023 A* conference |
| fwci | ≥ 0 or missing | Field-weighted citation impact |
| team_size | 1-99 | Papers with 100+ listed authors are excluded (OpenAlex truncates lists at 100) |
| multi_author | true/false | team_size ≥ 2 |
| alpha_field | true/false | Country × field where author lists are alphabetical more than 2 points above chance; excluded from position steps |
| alpha_paper | true/false | This paper has 3+ authors listed alphabetically by surname (robustness rule) |
| single_country | true/false | Every author affiliation is in the study country |
| position | first, middle, last | OpenAlex author position |
| is_first | true/false | Lead author |
| is_last | true/false | Senior author; false for single-author papers |
| is_corresponding | true/false | |
| author_id | OpenAlex author ID or missing | |
| local | true/false | Author lists an affiliation in the study country |
| inst_id | OpenAlex institution ID | First listed institution |
| career_age_proxy | integer ≥ 0 | Years since the author's first paper in this country's 2010-2025 sample. Left-censored at 2010; not a true career age |
| gcode | ISO-2 or empty | Country used for the name lookup: the study country if the author is local, else the first listed country |
| p_female | 0-1 or missing | Probability the first name is female (WGND 2.0) |
| gender_src | code, langexp, nocode, pooled, none, initials_or_missing | Which WGND file supplied p_female (see decisions D-004) |
| g80, g90, g95 | F, M, unknown | Gender at thresholds 0.80, 0.90, 0.95 |
| gender | F, M, unknown | Main coding, threshold 0.90 |

Gender is inferred and binary. It records how a name is usually gendered, not how a person identifies. Initials-only names are coded unknown and excluded from shares.

## 3. Gradient steps (Q1)

| Step | Rows used |
|---|---|
| 1 all authors | All author rows |
| 2 first authors | `is_first`, outside `alpha_field` cells |
| 3 last (senior) authors | `is_last` (multi-author papers), outside `alpha_field` cells |
| 4 corresponding authors | `is_corresponding`, all fields |

Builder ratio = women's share at a step ÷ women's share of all authors. A value below 1 means women are under-represented in that role relative to their presence.

Cells with fewer than 30 people of known gender are flagged `small_cell` and are not interpreted.

## 4. Constructed datasets (templates in `coded/templates/`)

Allowed values for all hand-coded sheets:

| Variable | Allowed values |
|---|---|
| gender | F, M, unknown (from public self-description: pronouns or titles) |
| technical_role, technical_background, non_technical_route, is_ceo, is_cto, technology_based_product, authored_technical_papers, authored_patents | yes, no, unknown |
| founding_title, title | free text as published |
| highest_degree | none, diploma, bachelor, master, doctorate, unknown |
| degree_field | engineering, computing, mathematics, natural science, health, business, social science, humanities, other, unknown |
| prior_employer_type | big technology firm, other private firm, startup, university or research institute, government, NGO or development agency, none, unknown |
| role_type (G) | founder, current technical lead |
| route_to_role (G) | technical, non-technical, mixed, unknown |
| position_type (H) | editor-in-chief, associate editor, programme chair, programme committee, keynote speaker, grant lead, committee member, academy fellow |
| venue_type (H) | journal, conference, funder, academy |
| level (I) | continental, national, donor programme |
| category (I) | presence, position, authorship, ownership, use |
| stc_domain (I) | science, technology, innovation, mixed |
| source_url | required for every coded value |

Indicator categories (Workstream I): presence = enrolment or share of workforce; position = share of senior posts; authorship = who leads or creates; ownership = who decides; use = access to technology.
