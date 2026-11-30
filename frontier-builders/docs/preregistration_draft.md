# Pre-registration draft (not yet deposited)

Section 9 of the guide asks for the questions, definitions and main analyses to be deposited on a public registry (for example OSF Registries) before the main analysis is run. That has not happened. The open-data results produced on 30 November 2026 should therefore be reported as a pilot and exploratory analysis. Deposit this plan, then re-run scripts 01-06 for the confirmatory analysis. A re-run will pull a newer OpenAlex snapshot.

## Questions and hypotheses
Q1-Q7 exactly as in Section 2 of the study guide, including "what would count against it".

## Data
- OpenAlex works 2010-2025, article and conference-paper, primary-topic field in the Physical Sciences (incl. engineering and computer science) and Life Sciences domains, with at least one author affiliated in Ghana, Nigeria, Kenya, Rwanda, South Africa (study) or Portugal, Chile (comparators).
- WGND 2.0 for gender; UNESCO UIS and World Bank for participation baselines.
- Planned, not yet obtained: PatentsView inventors (needs a USPTO Open Data Portal key), Lens.org African filings, hand-coded datasets F-K.

## Definitions
See `codebook.md`. Main threshold 0.90; builder = first or last author; frontier = top 10% within field and year of the citation-normalised percentile, and the Nature Index + CORE A* venue list.

## Main analyses
1. Q1: women's share at each step (all, first, last, corresponding) by country, field group and year, with Wilson 95% intervals; builder ratio; logistic regression of first (and last) authorship on gender with field, year, log team size, career-age proxy and institution controls, SEs clustered by paper.
2. Q2: the same shares inside and outside the frontier under both definitions; gender × frontier interaction; shares by citation decile.
3. Q4: country-level and country × field correlations between participation and builder share; country and year fixed-effects panel; decomposition of change in first-author share 2010-12 to 2023-25 into participation and access.

Proposed decision rule for Q4 (for the research team to confirm or change before deposit): a Pearson correlation of 0.7 or more between participation and builder share across country × field cells, with a builder ratio that does not vary with participation, counts as "participation strongly predicts builder share" and weakens the case for demoting headcount.

## Robustness
Thresholds 0.80 and 0.95; unknowns all women / all men; local authors only; first, last and corresponding as lead; score and venue frontiers; country-specific name matches only; paper-level alphabetical rule; cells under 30 reported but not interpreted.

## Validation gate
Hand-check 300 names per African country. If accuracy for women is below about 90%, revise the gender method before the confirmatory run.
