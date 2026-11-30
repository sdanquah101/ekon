# Ghana web-search enrichment: pilot protocol

Fixed on 30 November 2026, before any search. Sample: 100 firms drawn at random (seed 31) from `coded/stem_firms_ghana.csv`, in `coded/websearch_pilot/sample.csv`, split into four batches of 25.

## Questions per firm
1. **Identity:** is there a findable firm matching this name in Ghana? (yes / no / ambiguous)
2. **Activity:** what does it do, in 20 words or fewer? Is it a STEM firm under the frame's definition (`stem_firm_frame_protocol.md`)? (yes / no / unclear)
3. **Funders:** any public record of investment, grants, loans or accelerator funding, with funder names, dates and amounts.
4. **Status:** evidence that it is operating (dated recent activity, such as news, posts, job adverts or a current-year website) or that it has closed. Coded as active / likely active / likely closed / closed / unknown, with the date of the latest evidence.
5. **Founding year,** where stated.

## Evidence rules
- Every coded value cites a URL that was actually opened and read. Search-result snippets alone are not evidence.
- **Allowed:**
  - the firm's own website and its official social-media pages
  - news outlets
  - government or regulator pages
  - investor, accelerator and funder press releases or portfolio pages
- **Not opened:**
  - techcabal.com, techpoint.africa, weetracker.com and techcrunch.com, and any *.substack.com page (D-022)
  - Crunchbase, LinkedIn, F6S, PitchBook, ZoomInfo, Dun & Bradstreet and similar company databases
  - business directories (ghanayello, businessghana, yellowpages and the like)
- No personal data: no founder, employee or contact names, no emails, no phone numbers.

## Measures
- Yield: share of firms confirmed, share with an activity description, share with funders found, share with dated status evidence.
- Change in STEM classification against the existing list.
- Searches and pages per firm, to project the cost of all 1,004.
- A spot-check of 20 cited URLs by a second reader.
