# Invest Jizzakh 2.0: progress

Baseline: `0cc89e5` (live on 1 January 2027).

## Functionality to preserve
- Four languages (en, ru, uz, zh), language chooser, same-page switching, hreflang, sitemap, 404
- Pages: home, land and zones, investors (filter), sectors, costs and incentives, how to invest (enquiry form, copy and email), sources
- Source link, date and status on figures; district choropleth; zone table; company quotes and video reports
- Independent-guide notice; readable without JavaScript; GitHub Pages, Python generator

## Gaps and risks
- No verified plot list, coordinates, utility capacity or property prices
- Zone districts inferred from zone names; FEZ sites not placed
- Sharaf Rashidov zone area conflicts between sources (158 vs 118 ha)
- Translations not checked by native speakers
- No licensed industrial photo of Jizzakh, so the hero shows the district map
- Average-age figure left out: source page could not be re-opened

## Checklist (full brief: INVEST_JIZZAKH_2_MASTER_PLAN.md)
- [x] Record baseline; first-pass benchmarks (BENCHMARKS.md, one page per site)

### Phase 1: critical corrections (merged and live)
- [x] Water-use tax relief corrected against ORQ-1108 (lex.uz/ru/docs/7951016)
- [x] "Free land" wording replaced with "reported available"
- [x] Country filter uses arrays; BYD appears under China + Automotive
- [x] Map markers and coordinate list follow the filters
- [x] No horizontal scroll at 320 to 1920 px in four languages
- [x] build/data.py refuses to overwrite curated data
- [x] build/validate.py checks data, translations and internal links
- [ ] Verify remaining legal statements against primary law: art. 471 conditions and bands, art. 473 bands, land and lease rights, VAT and customs relief
- [ ] Re-open every source link
- [ ] Native-speaker check of translations

### Phase 2: strategic redesign (merged and live)
- [x] Grouped navigation with mobile menu; works without JavaScript
- [x] Why Jizzakh page with definitions and limits
- [x] Homepage: actions, sourced figures, reasons, announced projects, companies, costs, resources
- [x] Four languages; tested for overflow, menus, filters and links
- [ ] Opportunities section enters navigation with phase 3
- [ ] Regional comparison (phase 4)

### Phase 3: opportunities database (branch invest-2.0, merged and live)
- [x] 31 records in data/opportunities.json: 24 from decree PQ-35 (lex.uz/docs/8028084, annex 1), 7 from announcements
- [x] List with search, sector, district, cost and classification filters, sorting and reset
- [x] A printable brief page for each record, in four languages
- [ ] Filters for stage, infrastructure, partnership and verification: no data yet
- [ ] No record is confirmed as seeking a partner; ask the region or ministry
- [ ] Decree start dates in 2026 not checked for progress
- [ ] Market data, utilities and competitors not researched (phase 4)

### Next
Confirm with institutions which projects seek partners; then phase 4.

## Phase 4: economy and comparison (merged and live)
Done: /economy/ page with 2015-2025 regional product, real growth, wage (from 2017), fixed investment, exports (SIAT, data/regional.json); 2025 comparison with Syrdarya, Samarkand, Navoi and Uzbekistan; homepage regional product corrected from preliminary 53.0tn/8.2% to 64.5tn/8.0%.
Not done: sector structure, employment and unemployment, foreign direct investment by country and sector, imports and trade partners, industrial output series, graduates.
Per-person values are calculated from start-of-year population.

## Interactivity and fewer source notes (merged and live)
Sortable tables (sort menu on phones), selectable bar charts on /economy/, district map with details panel and available/total switch.
Source links hidden behind a footer "Show sources" button, except on costs, investor guide, project briefs and the sources page.

## Phase 5: investment map (merged and live)
Done: map page in four languages with district boundaries, zone, investor and project layers, district/sector/status filters, search, list synchronised with the map, precision label on every entry. Home page now leads with figures and projects; the land map stays on the Land page.
Not done: plot boundaries, own road/rail/airport/logistics layers (only visible on the background map), electricity/water/gas networks, workforce and environment layers. No verified coordinates or boundaries available for these.
Untested: background map tiles and real touch input.

## Phase 6: calculators (merged and live)
Done: operating cost, regional wage comparison, tax relief band check and project returns (NPV, IRR, payback, scenarios, break-even) in four languages; all client-side; `assets/calc.js` maths tested.
Not done: water tariff (no verified source, left blank); region-specific utility prices; modelling of accelerated depreciation, loans and loss carry-forward; relief amounts in money.
Untested: printing on a real printer, real touch input. Tax bands still need checking against primary law.

## Phase 7: launch readiness (merged and live)
Done:
- axe: no violations on 13 page types, 4 languages, 390 and 1440 px.
- Lighthouse (phone, local server, map tiles and photos blocked): accessibility, best practices and SEO 97 to 100; performance 90 to 99. Layout shift on load fixed.
- Internal links and anchors: no broken ones. Enquiry form validation and email handoff checked in 4 languages.
- Three dead sources fixed: zone land (ministry's current presentation, same figures), road distances (new source, disagreement listed), zone application review period (removed, could not be confirmed).
- Investor guarantees checked against the Law on Investments on lex.uz. Zone bands agree with invest.gov.uz and PwC.
- Monthly source link check (GitHub Actions) and update guide in README.

Open:
- Tax Code articles 471 and 473 not read in the law's own text.
- president.uz refused the automated browser; that link was not re-checked.
- Most other source links were checked only by the automated workflow, not re-read.
- No native-speaker review of ru, uz, zh. No test on a real phone. Map markers can overlap on small screens.

## Second independent review: corrections (merged and live)
Done:
- Calculators refuse values outside their range (negative staff, discount rate of -100%) and name the field to correct.
- Regional comparison uses January to September 2026 wages for every region by default; 2025 can be selected. Jizzakh default wage corrected from 5,511,000 to the published 5,506,400 soum.
- Exports 2025: $279.3m (statistics database) on every page; the $285m briefing figure is explained in the definition and on the sources page.
- Decree dates described as commissioning, checked against the column heading in PQ-35. 23 of 24 have passed.
- Projects grouped as open (0), under development (1) and announced (30).
- Project identifiers shown and searchable in the list and on the map.
- "Ask about this project" carries the project into the enquiry form and the email subject.
- Home "Compare operating costs" opens the regional comparison.
- No-state-guarantee condition (Tax Code art. 472) added to the costs page and the tax check; results marked as preliminary.
- Four sources known only from search extracts were opened and their figures confirmed.

Open, needs research or institutions: status of the 31 projects, projects that seek partners, project-level market studies, plots with utilities, supplier directory, district profiles, licensed industrial photos.

## Project status search, 1 January 2027 (merged and live)
- 14 of 31 projects searched in news and official sites; findings for 9 are on the opportunities page and the project briefs (`report`, `report_src`, `searched` in data/opportunities.json).
- Searched, nothing found: JZ-M20, JZ-S3, JZ-S18, JZ-S49, JZ-M30. Not searched yet: the other 17.
- No report clearly confirms that a decree project is operating. JZ-M12 moved to "Under implementation".
- Gazeta.uz, Spot, Kun.uz, Podrobno and Yangi O'zbekiston reports were read as search extracts only.
- A letter to the regional administration is drafted but on hold.

## Project status search, second part, 1 January 2027 (merged and live)
- All 31 projects searched: reports for 18, nothing for 13 (JZ-M20, S3, S49, M30, M15, M17, S12, S20, S37, S29, M26, S11, S6).
- No decree project is clearly confirmed as operating. Possible matches needing confirmation: JZ-S52 (BYD Yuan Up), JZ-S18 (Zarbdor cotton plant), JZ-M22 (Zomin appliances).
- JZ-A6 now placed in Sharaf Rashidov district (UzA, 24 January 2025).
- Avtoelon and Zarbdor administration reports were read as search extracts only.

## Planned Egizbulak supplier zone (merged and live)
- 200 ha zone for nuclear plant suppliers added to the land, costs and sectors pages as planned.
- Tax and customs decision was due by the end of 2026; no adopted text found on 1 January 2027. Check lex.uz again and update the land and costs pages.

## Building materials market page (merged and live)
- /market/ in four languages: 2024 imports by product, demand against supply for six product groups, buyers, risks and gaps.
- Trade figures: German Economic Team briefing (July 2026), read twice. Two import groups left out because their names are cut off in the source.
- Glass figures and the Kazakh import ban were read as search extracts only. Check whether the ban was extended after November 2026.

## Car parts market page (merged and live)
- /car-parts/ in four languages: 2025 imports by product group, six makers in the Jizzakh zone, demand against supply, buyers, rules, risks, gaps. Based on a research brief supplied by the owner; figures re-checked against sources.
- Opened and confirmed: HS 8708 and 8507 imports (Corplox, a UN Comtrade copy), ADM group makers, BYD supplier figures (UzA), PP-443, Gazeta.uz on the 1% duty.
- Search extracts only: output by carmaker January to October 2026 (UzDaily), ADM local content and imported parts (Anhor.uz, Avtostrada).
- Left out because not confirmed: 5% parts duty, tyre, glass, wiring and seat imports, Jizzakh battery plant capacity, glass oversupply.
- Uzbek spelling of "soliştir-" corrected across the site.

## 2027 tax law check (merged and live)
- Main rates confirmed unchanged; company property tax (1.5%) and turnover tax (4%) added. Signed law ZRU-1216 (29 December 2026) read through UzDaily reports only; the full text was not opened.
- New section costs/#industry: electrical equipment (PP-325), Forbes Global 2000 investors, real estate projects (ZRU-1205, through EY), logistics centres, greenhouses.
- 1% customs duty: in the December bill, but not mentioned in reports on the signed law. Wording corrected on the costs and car parts pages. Check the Customs Code art. 297 text on lex.uz.
- Gazeta.uz figures describe the bill before signature.
- Tax Code articles 471 and 473: no change reported in the sources read; not checked in the signed text.
- Uzbek capital "I" made consistent across the site.

## Electrical equipment market page (merged and live)
- /electrical/ in four languages, from a research brief supplied by the owner; figures re-checked against sources.
- Opened and confirmed: Corplox trade pages (codes 8504, 8536, 8537, 8544, 8501, 8418, 8450), PP-304 local content rules, Chirchiq transformer output, copper Regulation 1735.
- Search extracts only: public purchases and 25%/70% energy rule (UzDaily), 164 projects (Trend), NURA Electric and the 5,000 MVA plant (Frank.uz), EV chargers in Jizzakh (Spot.uz), regional output (UzDaily), Midea (president.uz).
- Corrected from the brief: Regulation 1735 on copper sales was repealed on 25 July 2022; the Zomin appliance plant is reported as operating at 4 million units a year, not planned at 1 million.
- Left out: duty rates, solar panel imports, Jizzakh Battery capacity, older zone plants, NEGU/HET purchases, solar and wind order estimates.
- Check next: what Decree UP-274 of 23 December 2026 changed in PP-304; current copper purchase rules.

## All PQ-35 projects (merged and live)
- data/decree.json: all 99 rows of PQ-35 annex 1, copied from lex.uz on 2 January 2027. District counts and sums match the decree subtotals; total cost differs by USD 2,000 (rounding). The 24 existing pq35 records match on district, cost, jobs and date.
- Page opportunities/pq35/ in four languages. Titles in en, ru, zh are our translations; uz is transliterated from the decree.
- Not done: report search for the 75 projects without a brief; capacity columns are stored but not shown.

## Import substitution page (merged and live)
- `imports/`: 30 HS headings, imports 2021 and 2025, China and Russia shares, related producers and decree plans. Data in `data/imports.json` (UN Comtrade public preview, accessed 2 January 2027).
- Not done: domestic output and buyers by group; other supplier countries; narrower HS lines inside each group.

## Feasibility briefs (merged and live)
- Cable and wire, car brakes and suspension, basalt wool insulation; four languages; data in data/feasibility.json.
- Fixes producer gaps on the import and electrical pages (basalt wool makers, car wiring and optical cable makers).
- Not established: costs, returns, domestic output, buyers, current operation of Avto Pad Systems and the optical cable venture.

## District profiles and interactive map (merged and live)
- 13 profile pages plus index; map can colour districts by population, investment, jobs, projects or land, with district card, names, reset and larger view.
- Population: stat.uz dataset 246, 1 January 2021 and 2026. Map background tiles not testable in the build sandbox.
- Not established: district wages, skills, utility capacity.

## Supplier directory (2 January 2027)
Merged and live. data/suppliers.json (6 own-page, 8 directory); */suppliers/. Contacts not called or messaged. jizplast.uz and jmz.uz did not open.

## Exports page (preview on invest-2.0, not merged)
- data/exports.json, page exports/ in four languages, from jizzaxstat.uz trade tables dated 13 Nov 2026.
- District exports are derived: published turnover minus published imports.
- Import composition table left out: metals and machinery rows appear swapped for 2024-2026. Confirm with the statistics office.
- Export "other" (74.8% in Jan-Sep 2026) is not itemised in the source.
