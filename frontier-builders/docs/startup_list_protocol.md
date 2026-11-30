# Workstream F step 1: funded-startup list protocol

Fixed on 30 November 2026, before collection. Later changes go in `decisions_log.md`.

This step builds the **firm list only**. It records no founder names and no personal data. Coding founders (steps 2-3) needs the data-protection and ethics steps in guide Section 9 first.

## Populations
| List | Firms | Funding event | Threshold | Period (announcement date) |
|---|---|---|---|---|
| Ghana | Technology-based startups headquartered in Ghana, or founded and mainly operating there | A publicly announced round: equity, debt, grant or a mix | ≥ US$100,000 disclosed | 1 Jan 2021 – 31 Oct 2026 |
| Africa-wide | Technology-based startups headquartered or mainly operating in any African country | As above | ≥ US$1,000,000 disclosed | 1 Jan 2024 – 31 Oct 2026 |

- The Ghana threshold is lower because Ghanaian rounds are small and few; the Africa-wide threshold keeps the list to a size that can be coded by hand.
- Amounts are recorded as reported, in the reported currency, with the US$ figure the source gives. Non-dollar amounts are converted at the source's own figure where given, otherwise left unconverted and flagged.
- Undisclosed amounts fail the threshold. They are counted, not listed.

## Exclusions
- Funds, fund closes and investments into funds (e.g. a DFI investing in a VC fund)
- Grants or prize programmes announced without named recipient firms
- Partnerships, contracts and licences that are not financing
- Acquisitions and exits (recorded separately if met; not funding rounds)
- Established non-startup companies (listed, or founded more than 15 years before the round), unless the source calls them a startup
- Firms whose product is not technology-based. Recorded as `technology_based_product = no` and kept in the file, but excluded from the analysis list.

## Sources
Checked on 30 November 2026 (D-022):
- **Main source:** Disrupt Africa (disruptafrica.com). Its robots.txt allows all agents, and no terms-of-use page restricting access was found. Monthly archive pages were fetched at one request every 2 seconds with a standard client and no browser impersonation. Raw HTML is kept unchanged in `raw/startups/`.
- **Supplement for Ghana:** company, investor and government press releases found by web search, read one at a time.
- **Not used:**
  - WeeTracker and Africa: The Big Deal's newsletter (Substack): their terms prohibit automated access or scraping.
  - TechCabal (terms could not be read, HTTP 403) and Techpoint Africa (HTTP 403 to this client).
  - TechCrunch: robots.txt disallows Anthropic's crawler.
- **Recommended:** Africa: The Big Deal has invited African researchers to work on its full database (guide F7). Request access, and use it to check this list's coverage.

## Variables (firm sheet `coded/F_firms_*.csv`, extends `coded/templates/F_firms.csv`)
`firm_id, firm_name, country, sector, round_type (pre-seed, seed, series A/B/C+, debt, grant, mixed, undisclosed), amount_reported, currency, amount_usd, announced_date, technology_based_product (yes/no/unknown), funding_threshold_met, list_source, list_source_url, coder, date_coded, notes`

One row per funding event. A firm with several rounds has several rows, linked by `firm_id`.

## Procedure
1. `scripts/14_startup_archive.py` fetches the monthly archive pages and lists every headline.
2. Headlines are screened for funding events with a recall-first rule (raises, secures, closes, funding, investment, grant, $, €, £, etc.). Country is taken from the headline's demonym and confirmed in the article.
3. Candidate articles are fetched and their opening paragraphs extracted. Each candidate is coded by hand against the inclusion rules, with the article URL as the source.
4. Ghana: web search for additional announcements, coded the same way.
5. Freeze on the date of collection. Double-code a 10-20% sample (guide Section 7) and report kappa for `round_type`, `technology_based_product` and the inclusion decision.

## Limits
One news source captures only part of announced funding. Its coverage can be checked against The Big Deal's database once access is granted. Announced amounts are as reported and are not audited.

## Status (30 Nov 2026)
- Africa-wide period is Jan 2023 – Jul 2024, not Jan 2024 – Oct 2026 (D-026); coded from headlines only.
- Ghana rows from The Innovation Spark could not be re-read in this session (D-025); `verified_by_second_read` marks them.
- Double-coding: `coded/F_double_code_sample_blind.csv` holds a 15% random sample of the Africa-window headlines (seed 11) for a second coder; compare with `coded/F_headline_decisions.csv` using `scripts/09_kappa.py`.
