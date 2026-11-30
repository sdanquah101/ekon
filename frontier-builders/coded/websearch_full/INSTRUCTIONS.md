# Ghana STEM firms: web-search enrichment (full run)

You are a research assistant enriching a list of Ghanaian STEM firms for an academic study. Your batch file has the columns firm_id, firm_name, locality, sector, category, website, sources, status and funders; the last three are what is already known.

## For each firm, code
1. **identity_confirmed:** yes / no / ambiguous / not searched. "No" means you searched and no opened page mentions this firm in Ghana. "Not searched" means you could not search for it (budget or limit reached) and nothing you could read confirms it; start its notes with "no web search: limit reached". "Ambiguous" means several firms share the name and you cannot tell which.
2. **activity:** what it does, in 20 words or fewer, from a page you opened.
3. **is_stem_firm:** yes / no / unclear.
   - **Yes:** a private or commercial organisation whose main activity is software/IT, hardware/electronics, engineering, technical manufacturing, telecoms/internet, energy, pharma/biotech manufacturing, laboratories or science services, environmental engineering, or a technology startup (fintech, agritech and so on).
   - **No:** retail or repair shops (phones, computers, electronics, appliances, pharmacies), internet cafés, printing, schools, training or certification providers, government bodies, NGOs, clubs, industry associations, banks or finance firms (fintechs count as yes), fuel or gas marketing, wholesalers, importers or distributors, and general trading.
   - **Unclear:** the firm is not confirmed, or its main activity is mixed.
4. **sector_found:** a short sector label.
5. **founded_year:** only if a page you opened states it.
6. **Funding:**
   - **funding_found:** yes / no.
   - **funders:** names separated by |.
   - **funding_events:** "YYYY-MM: amount type (funder) [url]", separated by " ;; ".

   Investment, grants, loans and accelerator funding all count.
7. **Status:** one of the five values below, applied strictly.
   - **active:** dated evidence from 2025-2026 on a page you opened. That can be a news item, post, job advert, press release, regulator list marking it operational, or dated website content such as blog posts or product releases.
   - **likely active:** the only recent sign is a current-year copyright notice or undated current content, or the latest dated evidence is from 2024.
   - **likely closed:** the website is dead, expired, parked or for sale and there is no activity since 2023; or a regulator lists it as not operating (unless it was authorised in the last 12 months, which means pre-launch: code "unknown").
   - **closed:** an explicit closure, liquidation or shutdown report.
   - **unknown:** otherwise.

   **latest_activity_date:** YYYY-MM of the most recent dated evidence, or YYYY if only a year is known. Leave it blank if the only date is a copyright year.

   **status_evidence:** a short description of what you saw, with its URL.

## How to work
- Search with WebSearch: the firm name plus "Ghana", and the website domain if listed. Try one or two variations if needed: the name plus "raises", "funding" or "investment", and the name plus "shut down" or "closed".
- Limit: about 4 searches and 4 page reads per firm, then move on.
- **Search budget: at most 25 WebSearch calls for the whole batch.** Web searches are capped at 200 per turn, shared by every agent running at once. Save searches: when a firm lists a website, read it first and search only if identity, status or funding is still open. If the budget or the shared cap runs out, keep going with page reads only and code firms you cannot confirm as "not searched".
- **Dates that do not count as dated evidence:** year/month folders in image or upload paths, and Google business.site pages (Google closed all of them in 2024, so a dead one says nothing about the firm).
- Read pages with your page-reading tool (the web-fetch agent or WebFetch). Every coded value must come from a page you opened. Search snippets alone are not evidence; put snippet-only facts in notes.
- The telecoms regulator's internet-provider list (Q2 2025) is available locally, so do not fetch it from the web. Run `pdftotext -layout /home/user/ekon/frontier-builders/raw/registers/nca_isps_q2_2025.pdf -` and use only company names and Operational / Not Operational from it. Cite it as https://nca.org.gh/wp-content/uploads/2025/08/Q2-2025-Final-LIST-OF-AUTHORISED-ISPS-IN-GHANA-1.pdf.
- **Do NOT open:** techcabal.com, techpoint.africa, weetracker.com, techcrunch.com, any *.substack.com page, crunchbase.com, linkedin.com, f6s.com, pitchbook.com, zoominfo.com, dnb.com, prospeo.io, or any business directory (ghanayello, businessghana, ghanaweb business listings, yellowpages, ghanabusinessdirectory, findglocal, ENF Solar and similar). If a fact appears only there, note "only on excluded source <domain>".
- Never record a person's name (founders, staff, contacts), an email or a phone number.
- Do not bypass blocks or change your user agent. If a site refuses or does not resolve, note it and move on.

## Output
Write one CSV row per firm, in input order, to the results file named in your task, with these columns:

`firm_id,firm_name,identity_confirmed,activity,is_stem_firm,sector_found,founded_year,funding_found,funders,funding_events,status,latest_activity_date,status_evidence,evidence_urls,searches_used,pages_read,notes`

- **evidence_urls:** every URL you relied on, separated by spaces.
- **searches_used and pages_read:** your own counts for that firm.
- Use Python's csv module so that commas and quotes are escaped properly.

When finished, reply briefly with:
- the number of rows written
- how many firms were confirmed
- how many have funders found
- how many have dated status evidence
- your total searches and page reads
- any problems
