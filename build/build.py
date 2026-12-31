"""Builds en/index.html from data/*.json. Run: python3 build/build.py [--preview out.html]"""
import json, sys, math, base64, re, urllib.parse
from pathlib import Path
from html import escape as e
R = Path(__file__).resolve().parent.parent
load = lambda n: json.loads((R / "data" / n).read_text(encoding="utf-8"))
S, Z, I, P = load("sources.json"), load("zones.json"), load("investors.json"), load("points.json")

def src(k):
    u, n, d = S[k]
    return f'<a class="src" href="{e(u)}" target="_blank" rel="noopener">{e(n)}, {e(d)}</a>'
def tag(s): return f'<span class="tag {s.lower()}">{s}</span>'
ha = lambda x: f"{x:,.1f}"

total, free = sum(z["total"] for z in Z), sum(z["free"] for z in Z)
span = sum(math.sqrt(z["total"]) for z in Z)
parcels = "".join(
    f'<a class="parcel" href="#zone-{z["id"]}" style="--w:{math.sqrt(z["total"])/span*100:.2f}" '
    f'aria-label="{e(z["name"])}: {ha(z["free"])} of {ha(z["total"])} hectares free">'
    f'<i style="height:{z["free"]/z["total"]*100:.1f}%"></i><b>{z["id"]}</b></a>' for z in Z)
zrows = "".join(
    f'<tr id="zone-{z["id"]}"><th scope="row"><b>{z["id"]}</b><span>{e(z["name"])}<small>{e(z["type"])}</small></span></th>'
    f'<td>{ha(z["total"])}</td><td class="free">{ha(z["free"])}</td></tr>' for z in Z)
irows = "".join(
    f'<li><div><h3>{e(x["name"])}</h3><p>{e(x["what"])}</p><p class="meta">{e(x["from"])}. {src(x["src"])}</p></div>'
    f'<button type="button" data-p="{x["point"]}" data-n="{e(x["name"])}">Show on map</button></li>' for x in I)

body = "Company:\nCountry:\nSector:\nInvestment range (USD):\nLand needed (ha):\nPower needed (MW):\nTiming:\nQuestion:\n"
CONTACT = "info@fezjizzakh.uz"
mail = f"mailto:{CONTACT}?subject={urllib.parse.quote('Investment enquiry: Jizzakh')}&body={urllib.parse.quote(body)}"

page = f'''<!DOCTYPE html>
<html lang="en" data-palette="a"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Invest in Jizzakh: zone land, investors and costs (independent guide)</title>
<meta name="description" content="Independent guide to investing in Jizzakh, Uzbekistan: free land by zone, foreign investors already there, wages, energy tariffs and contacts, with sources.">
<meta property="og:title" content="Invest in Jizzakh: an independent guide"><meta property="og:description" content="Zone land, investors and costs, with sources.">
<link rel="stylesheet" href="../assets/vendor/leaflet.css"><link rel="stylesheet" href="../assets/site.css"></head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header><a class="brand" href="#main">Invest in Jizzakh</a><span class="indep">Independent guide, not a government website</span>
<nav aria-label="Sections"><a href="#land">Land</a><a href="#investors">Investors</a><a href="#costs">Costs</a><a href="#sectors">Sectors</a></nav>
<a class="ask" href="#ask">Ask a question</a></header>
<main id="main">

<section class="top" id="land">
 <div class="intro">
  <h1>Where can you build in Jizzakh?</h1>
  <p class="lead">Five economic and industrial zones list <strong>{ha(free)} of {ha(total)} hectares</strong> as free. Most of it is outside the main free economic zone.</p>
  <ul class="routes"><li><a href="#zones">Compare the zones</a></li><li><a href="#investors">See who is here</a></li><li><a href="#ask">Ask about a plot</a></li></ul>
  <p class="warn">{tag("Unconfirmed")} The ministry brochure carries no date, and we have no verified list of individual plots. Confirm availability with the zone directorate.</p>
 </div>
 <figure class="plan">
  <div class="parcels">{parcels}</div>
  <figcaption><span class="key freek"></span> Free land <span class="key"></span> Not listed as free. Squares are to scale by area. They do not show a zone's shape or position.</figcaption>
  <table id="zones"><thead><tr><th scope="col">Zone</th><th scope="col">Total, ha</th><th scope="col">Free, ha</th></tr></thead><tbody>{zrows}</tbody>
  <tfoot><tr><th scope="row">All five</th><td>{ha(total)}</td><td>{ha(free)}</td></tr></tfoot></table>
  <p class="meta">{src("brochure")}. A December 2025 report gives 118 ha for the Sharaf Rashidov zone, not 158. {src("infra")}</p>
 </figure>
</section>

<section class="figures" aria-label="Investment results and targets">
 <div class="actual"><b>$1.4bn</b><p>Foreign investment used in the region over the year reported in January 2026</p><p class="meta">{tag("Actual")} {src("pres")}</p></div>
 <div class="goal"><b>$6.3bn</b><p>Foreign investment the region aims to attract in 2027</p><p class="meta">{tag("Target")} {src("reg")}</p></div>
 <div class="goal"><b>80</b><p>Projects planned for 2027, worth about $455m, with 18,800 jobs. A separate list from the $6.3bn target.</p><p class="meta">{tag("Planned")} {src("reg")}</p></div>
</section>

<section id="investors" class="here">
 <div><h2>Who is already here</h2><ul class="firms">{irows}</ul></div>
 <div class="mapwrap"><div id="map" role="region" aria-label="Map of investors, approximate locations"><p>The map needs a connection. Locations are listed below it.</p></div>
  <ol class="coords">{"".join(f"<li><span>{e(p[2])}</span><span>{p[0]:.2f}° N, {p[1]:.2f}° E</span></li>" for p in P)}</ol>
  <p class="meta">Locations are approximate, at town or district level.</p></div>
</section>

<section id="costs" class="costs">
 <h2>What it costs</h2>
 <table><thead><tr><th scope="col">Item</th><th scope="col">Soum</th><th scope="col">US dollars</th><th scope="col">Source</th></tr></thead><tbody>
  <tr><th scope="row">Average monthly wage, Jizzakh</th><td>5.51 million</td><td>≈$456</td><td>{src("wage")}</td></tr>
  <tr><th scope="row">Business electricity, base tariff, per kWh</th><td>1,100</td><td>≈$0.09</td><td>{src("tar")}</td></tr>
  <tr><th scope="row">Business natural gas, per m³</th><td>2,000</td><td>≈$0.17</td><td>{src("tar")}</td></tr>
  <tr><th scope="row">From Jizzakh city to Tashkent</th><td colspan="2">180 km</td><td>{src("loc")}</td></tr>
  <tr><th scope="row">From Jizzakh city to Samarkand</th><td colspan="2">90 km</td><td>{src("loc")}</td></tr>
 </tbody></table>
 <p class="meta">Converted at 12,084 soum per dollar. {src("fx")}. Some users pay time-of-day tariffs.</p>
</section>

<section id="sectors" class="sectors">
 <h2>Three sectors to look at first</h2><p class="meta">Our analytical suggestion, not an official list.</p>
 <div class="sec"><h3>Auto and EV parts</h3><p><strong>Why here.</strong> BYD and ADM Jizzakh assemble vehicles in the region.</p><p><strong>Check first.</strong> Purchase volumes, quality standards and skilled staff.</p></div>
 <div class="sec"><h3>Agro-processing</h3><p><strong>Why here.</strong> 7,000 ha of new orchards and vineyards are planned for 2027. {src("reg")}</p><p><strong>Check first.</strong> Water supply, seasonality and cold storage.</p></div>
 <div class="sec"><h3>Electrical equipment and renewables</h3><p><strong>Why here.</strong> Large solar plants by Huadian and Masdar operate in the region.</p><p><strong>Check first.</strong> Grid connection, power purchase terms and local demand for equipment.</p></div>
</section>

<section id="ask" class="askbox">
 <div><h2>Ask a question</h2><p>Your email app opens with a short template addressed to the Jizzakh free economic zone directorate. This site stores nothing, and we cannot guarantee a reply.</p></div>
 <div><p class="actions"><a class="btn" href="{mail}">Open email template</a><button type="button" id="copy">Copy text</button><span id="status" role="status"></span></p>
 <p><a href="tel:+998722215303">+998 72 221 53 03</a><br>{CONTACT}<br><a href="https://fezjizzakh.uz/" target="_blank" rel="noopener">fezjizzakh.uz</a></p></div>
</section>
</main>
<footer><p>Invest in Jizzakh is an independent information site, not an official government website. It is not legal or investment advice. Sources checked 31 December 2026.</p></footer>
<div class="picker" role="group" aria-label="Preview palette"><span>Palette</span><button type="button" data-pal="a" aria-pressed="true">A: Glass</button><button type="button" data-pal="b" aria-pressed="false">B: Steppe</button></div>
<script id="pts" type="application/json">{json.dumps(P)}</script>
<script id="tpl" type="application/json">{json.dumps(body)}</script>
<script src="../assets/vendor/leaflet.js"></script><script src="../assets/site.js"></script>
</body></html>'''
(R / "en" / "index.html").write_text(page, encoding="utf-8")

if "--preview" in sys.argv:
    out = Path(sys.argv[sys.argv.index("--preview") + 1])
    css = (R/"assets/site.css").read_text()
    css = re.sub(r'url\(fonts/([^)]+)\)', lambda m: "url(data:font/woff2;base64,"+base64.b64encode((R/"assets/fonts"/m[1]).read_bytes()).decode()+")", css)
    h = page.replace('<link rel="stylesheet" href="../assets/vendor/leaflet.css"><link rel="stylesheet" href="../assets/site.css">',
                     "<style>"+(R/"assets/vendor/leaflet.css").read_text()+css+"</style>")
    for f in ["vendor/leaflet.js", "site.js"]:
        h = h.replace(f'<script src="../assets/{f}"></script>', "<script>"+(R/"assets"/f).read_text().replace("</script","<\\/script")+"</script>")
    out.write_text(h, encoding="utf-8")
print("free", free, "total", total)
