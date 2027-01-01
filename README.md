# Invest in Jizzakh

Independent guide to investing in Jizzakh region. Not an official government website.

- `build/build.py`: run `python3 build/build.py` (needs `beautifulsoup4`) after changing data, page text or translations. It writes `index.html`, `en/`, `ru/`, `uz/`, `zh/`, `404.html` and `sitemap.xml`. Do not edit those by hand.
- `data/`: shared facts (zones, investors, map points, sources) and translations (`data/i18n/`).
- If you change an English sentence, update its key in each file in `data/i18n/`. The build lists anything untranslated.
- `build/data.py` recreated the data files on 1 January 2027. It now refuses to run over them unless given `--force`.
- Run `python3 build/validate.py` after changing data. Plan and status: `INVEST_JIZZAKH_2_MASTER_PLAN.md`, `PROJECT_PROGRESS.md`.

The enquiry address is `CONTACT` in `build/build.py`. Photos load from Wikimedia Commons; map tiles from OpenStreetMap.

`data/districts.json` holds simplified district outlines from the Ochiq Tuman boundary file: © OpenStreetMap contributors, ODbL 1.0, with HDX COD-AB (CC BY-IGO) and pdlpad/SOATO (CC BY 4.0) components. Not official boundaries.
