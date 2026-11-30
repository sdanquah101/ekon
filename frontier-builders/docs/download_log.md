# Download log

Every download with source, release or version, date and query. Raw JSON logs are in `raw/openalex/*_download.json` and `raw/baselines/download_log.json`.

| Source | Version / release | Date (UTC) | Query or filter | Result |
|---|---|---|---|---|
| OpenAlex API | live index | 2026-11-30T01:30 | `authorships.institutions.country_code:CL,type:article\|conference-paper,is_retracted:false,publication_year:2010-2025,primary_topic.field.id:15\|16\|17\|19\|21\|22\|23\|25\|26\|31\|11\|13\|24\|28\|30`, sliced by year × field | 129,322 works, 1,117,907 author rows |
| OpenAlex API | live index | 2026-11-30T01:11 | `authorships.institutions.country_code:GH,type:article\|conference-paper,is_retracted:false,publication_year:2010-2025,primary_topic.field.id:15\|16\|17\|19\|21\|22\|23\|25\|26\|31\|11\|13\|24\|28\|30`, sliced by year × field | 29,215 works, 158,282 author rows |
| OpenAlex API | live index | 2026-11-30T01:12 | `authorships.institutions.country_code:KE,type:article\|conference-paper,is_retracted:false,publication_year:2010-2025,primary_topic.field.id:15\|16\|17\|19\|21\|22\|23\|25\|26\|31\|11\|13\|24\|28\|30`, sliced by year × field | 42,733 works, 263,006 author rows |
| OpenAlex API | live index | 2026-11-30T01:30 | `authorships.institutions.country_code:NG,type:article\|conference-paper,is_retracted:false,publication_year:2010-2025,primary_topic.field.id:15\|16\|17\|19\|21\|22\|23\|25\|26\|31\|11\|13\|24\|28\|30`, sliced by year × field | 200,908 works, 820,202 author rows |
| OpenAlex API | live index | 2026-11-30T01:33 | `authorships.institutions.country_code:PT,type:article\|conference-paper,is_retracted:false,publication_year:2010-2025,primary_topic.field.id:15\|16\|17\|19\|21\|22\|23\|25\|26\|31\|11\|13\|24\|28\|30`, sliced by year × field | 248,636 works, 1,795,355 author rows |
| OpenAlex API | live index | 2026-11-30T01:07 | `authorships.institutions.country_code:RW,type:article\|conference-paper,is_retracted:false,publication_year:2010-2025,primary_topic.field.id:15\|16\|17\|19\|21\|22\|23\|25\|26\|31\|11\|13\|24\|28\|30`, sliced by year × field | 4,632 works, 27,977 author rows |
| OpenAlex API | live index | 2026-11-30T01:31 | `authorships.institutions.country_code:ZA,type:article\|conference-paper,is_retracted:false,publication_year:2010-2025,primary_topic.field.id:15\|16\|17\|19\|21\|22\|23\|25\|26\|31\|11\|13\|24\|28\|30`, sliced by year × field | 193,797 works, 1,216,700 author rows |
| World Gender Name Dictionary 2.0 (Harvard Dataverse doi:10.7910/DVN/MSEGSJ) | version 1, released 2023-03-21 | 2026-11-30 01:08 | files: name-gender-code, name-gender-code_langexp, name-gender_nocode, code-langcode | full files |
| UNESCO UIS API | release current on date | 2026-11-30T01:24 | indicator FRESP.THC, 7 countries | see `clean/baselines.csv` |
| UNESCO UIS API | release current on date | 2026-11-30T01:24 | indicator FRESP.TFTE, 7 countries | see `clean/baselines.csv` |
| UNESCO UIS API | release current on date | 2026-11-30T01:24 | indicator FRESP.SP.THC.HIEDUSP, 7 countries | see `clean/baselines.csv` |
| UNESCO UIS API | release current on date | 2026-11-30T01:25 | indicator FGP.5T8.F500600700, 7 countries | see `clean/baselines.csv` |
| World Bank API v2 | release current on date | 2026-11-30T01:25 | indicator SE.TER.GRAD.FE.SI.ZS, 7 countries | see `clean/baselines.csv` |
| UNESCO UIS data release | 20261125-0771d5ca (STI theme updated 24/11/2026) | 2026-11-30 | | |
| Nature Index journal list | FAQ question 18, current 12-month window | 2026-11-30 01:26 | https://www.nature.com/nature-index/faq | 178 venues |
| CORE conference ranking | CORE2023 | 2026-11-30 01:26 | portal.core.edu.au export, rank A* | 60 conferences |
| PatentsView | — | 2026-11-30 | bulk tables | not downloaded: USPTO Open Data Portal returns 401 without an API key |
| SCImago Journal Rank | — | 2026-11-30 | journal list export | not downloaded: 403 to automated requests |
