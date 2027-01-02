# Invest in Jizzakh

Independent guide to investing in Jizzakh region. Not an official government website.

- `build/build.py`: run `python3 build/build.py` (needs `beautifulsoup4`) after changing data, page text or translations. It writes `index.html`, `en/`, `ru/`, `uz/`, `zh/`, `404.html` and `sitemap.xml`. Do not edit those by hand.
- `data/`: shared facts (zones, investors, map points, sources) and translations (`data/i18n/`).
- If you change an English sentence, update its key in each file in `data/i18n/`. The build lists anything untranslated.
- `build/data.py` recreated the data files on 1 January 2027. It now refuses to run over them unless given `--force`.
- Run `python3 build/validate.py` after changing data. Plan and status: `INVEST_JIZZAKH_2_MASTER_PLAN.md`, `PROJECT_PROGRESS.md`.

The enquiry address is `CONTACT` in `build/build.py`. Photos load from Wikimedia Commons; map tiles from OpenStreetMap.

`data/districts.json` holds simplified district outlines from the Ochiq Tuman boundary file: © OpenStreetMap contributors, ODbL 1.0, with HDX COD-AB (CC BY-IGO) and pdlpad/SOATO (CC BY 4.0) components. Not official boundaries.

## How to update the site

Edit files in `data/` or `build/`, never the generated pages in `en/`, `ru/`, `uz/`, `zh/`. Then:

```
pip install beautifulsoup4
python3 build/build.py
python3 build/validate.py
```

| Task | Where |
|---|---|
| Add an investment project | `data/opportunities.json` (`items`; title, capacity and note carry all four languages) |
| Update a headline figure | `data/indicators.json`, with its source key |
| Update regional statistics | `data/regional.json` |
| Add a source | `data/sources.json`: link, name, publication date, date checked |
| Update tax or legal text | the `costs` page in `build/build.py`; tax bands are also in `relief()` in `assets/calc.js` |
| Add an investor | `data/investors.json`, and a location in `data/points.json` if one is verified |
| Update a zone | `data/zones.json` |
| Add a translation | `data/i18n/ru.json`, `uz.json`, `zh.json`, keyed by the English text |
| Add a photograph | the photo list in `build/build.py`; use licensed photos and name the author |

Publishing: push to `main`; GitHub Pages deploys it. Check the "pages build and deployment" run under Actions, then open the site.

Source links are checked on the 1st of each month by the "Check source links" workflow. It reports failures and changes nothing.

The car parts PDF (`assets/car-parts-brief.pdf`) is made by `python3 build/brief.py`. Its figures are typed into that script: when you change the car parts page, change them there too and run it again.
