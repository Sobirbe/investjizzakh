"""Checks the shared data. Run: python3 build/validate.py (exit code 1 on any problem)."""
import json, re, sys
from pathlib import Path
R = Path(__file__).resolve().parent.parent
load = lambda n: json.loads((R/"data"/n).read_text(encoding="utf-8"))
S, Z, I, P = load("sources.json"), load("zones.json"), load("investors.json"), load("points.json")
bad = []
for k, v in S.items():
    if len(v) != 4 or not v[0].startswith("https://"): bad.append(f"source {k}: needs https URL, name, published, checked")
for name, items, key in (("zone", Z, "id"), ("investor", I, "name")):
    ids = [x[key] for x in items]
    bad += [f"duplicate {name}: {i}" for i in set(ids) if ids.count(i) > 1]
for z in Z:
    if not 0 <= z["free"] <= z["total"]: bad.append(f"zone {z['id']}: available area outside 0..total")
for x in I:
    bad += [f"investor {x['name']}: missing {f}" for f in ("name", "short", "from", "countries", "sector", "status", "what", "src") if not x.get(f)]
    if x["src"] not in S: bad.append(f"investor {x['name']}: unknown source {x['src']}")
    if x["point"] is not None and not 0 <= x["point"] < len(P): bad.append(f"investor {x['name']}: unknown map point")
for lat, lon, label in P:
    if not (39 < lat < 42 and 66 < lon < 70): bad.append(f"map point outside Jizzakh area: {label}")
O = load("opportunities.json")
ids = [o["id"] for o in O["items"]]
bad += [f"duplicate opportunity: {i}" for i in set(ids) if ids.count(i) > 1]
for o in O["items"]:
    if o["src"] not in S: bad.append(f"{o['id']}: unknown source")
    if o["sector"] not in O["sectors"] or o["district"] not in O["districts"]: bad.append(f"{o['id']}: unknown sector or district")
    for k in o["report_src"]:
        if k not in S: bad.append(f"{o['id']}: unknown report source {k}")
    for f in ("title", "capacity", "note", "report"):
        if o[f] and (len(o[f]) != 4 or not all(o[f])): bad.append(f"{o['id']}: {f} needs four languages")
keys = [set(load(f"i18n/{l}.json")) for l in ("ru", "uz", "zh")]
bad += [f"translation missing in one language: {k[:70]}" for k in sorted(set().union(*keys) - set.intersection(*keys))]
for page in R.glob("*/**/index.html"):
    for href in re.findall(r'href="(\.[^"#?]*)', page.read_text(encoding="utf-8")):
        t = (page.parent/href).resolve()
        if not (t/"index.html" if href.endswith("/") else t).exists(): bad.append(f"broken link in {page.relative_to(R)}: {href}")
print("\n".join(bad) or "data checks passed"); sys.exit(bool(bad))
