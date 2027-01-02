import hashlib
"""Builds the pages in four languages, sitemap and 404 from data/*.json. Run: python3 build/build.py"""
import json, math, sys, urllib.parse
from pathlib import Path
from html import escape as e
R = Path(__file__).resolve().parent.parent
load = lambda n: json.loads((R/"data"/n).read_text(encoding="utf-8"))
S, Z, I, P = load("sources.json"), load("zones.json"), load("investors.json"), load("points.json")
BASE = "https://sobirbe.github.io/investjizzakh/"
CONTACT = "info@fezjizzakh.uz"   # change the enquiry endpoint here
PHONE = "+998 72 221 53 03"
PAGES = [("why","Why Jizzakh"),("economy","Economy"),("opportunities","Opportunities"),("sectors","Sectors"),("imports","Import substitution"),("suppliers","Supplier directory"),("exports","Exports"),("feasibility","Feasibility briefs"),("market","Building materials market"),("car-parts","Car parts market"),("electrical","Electrical equipment market"),("land","Land and zones"),("map","Investment map"),("investors","Investors"),("costs","Costs and incentives"),("calculators","Calculators"),("invest","Investor guide"),("sources","About and sources")]
NAV = [("Why Jizzakh", ("why","economy","investors"), [("why/","Overview"),("economy/","Economy since 2015"),("economy/#compare","Compare with neighbours"),("why/#numbers","Region in numbers"),("why/#workforce","Workforce"),("why/#transport","Transport"),("why/#limits","Limits to check"),("investors/","Existing investors")]),
 ("Opportunities", ("opportunities",), [("opportunities/","All projects"),("opportunities/pq35/","All 99 decree projects"),("opportunities/#classes","How we classify")]),
 ("Sectors", ("sectors","imports","suppliers","exports","feasibility","market","car-parts","electrical"), [("imports/","Import substitution"),("suppliers/","Supplier directory"),("exports/","Exports"),("feasibility/","Feasibility briefs"),("market/","Building materials market"),("car-parts/","Car parts market"),("electrical/","Electrical equipment market"),("sectors/#auto","Auto and EV parts"),("sectors/#agro","Agro-processing"),("sectors/#energy","Electrical equipment and renewables"),("sectors/#waste","Waste and recycling"),("sectors/#tourism","Zomin tourism")]),
 ("Map and land", ("land","map","districts"), [("map/","Investment map"),("districts/","District profiles"),("land/","Zones and available land"),("land/#egizbulak","Planned supplier zone"),("investors/#investor-map","Investor map")]),
 ("Costs and incentives", ("costs","calculators"), [("calculators/","Calculators"),("costs/","Wages and energy"),("costs/#taxes","Tax rates"),("costs/#incentives","Zone incentives"),("costs/#industry","Relief by industry"),("costs/#guarantees","Investor guarantees")]),
 ("Investor guide", ("invest",), [("invest/","Steps and documents"),("invest/#contacts","Contacts"),("invest/#enquiry","Send an enquiry")]),
 ("About", ("sources",), [("sources/#about","About this guide"),("sources/","Sources and method")])]

def src(*ks):
    return " ".join(f'<a class="src" href="{e(S[k][0])}" target="_blank" rel="noopener">{e(S[k][1])}, {e(S[k][2])}</a>' for k in ks)
def tag(s): return f'<span class="tag {s.split()[0].lower()}">{s}</span>'
ha = lambda x: f"{x:,.1f}"
total, free = sum(z["total"] for z in Z), sum(z["free"] for z in Z)

def ver(f):
    return hashlib.sha1((R/"assets"/f).read_bytes()).hexdigest()[:8]

def choropleth(link=""):
    G = load("districts.json")
    zone = {z["id"]: z for z in Z}
    shade = {"1708209": ("d3", "A", "A", "Gallaorol"), "1708218": ("d2", "B", "B, E", "Zomin"), "1708212": ("d1", "D", "D", "Sharaf Rashidov")}
    base = "".join(f'<path d="{v["d"]}"/>' for k, v in G["districts"].items() if k not in shade)
    marks = labels = ""
    for k, (cls, zid, letters, name) in shade.items():
        v, z = G["districts"][k], zone[zid]
        x, y = v["at"]
        tot = z["total"] + (zone["E"]["total"] if zid == "B" else 0)
        marks += f'<a class="{cls}" data-z="{zid}" data-free="{z["free"]}" data-total="{tot:.1f}" href="{link}#zone-{zid}" aria-label="{e(z["name"])}: {ha(z["free"])} of {ha(z["total"])} hectares reported as available"><path d="{v["d"]}"/></a>'
        labels += f'<text class="nm" x="{x - (30 if zid == "D" else 0)}" y="{y-(68 if zid == "D" else 34)}">{name}</text><text class="big" data-z="{zid}" x="{x}" y="{y+8}">{ha(z["free"])}</text><text x="{x}" y="{y+42}">{letters}</text>'
    names = {'1708201': 'Arnasoy', '1708204': 'Bakhmal', '1708209': 'Gallaorol', '1708212': 'Sharaf Rashidov', '1708215': 'Dustlik', '1708218': 'Zomin', '1708220': 'Zarbdor', '1708223': 'Mirzachul', '1708225': 'Zafarobod', '1708228': 'Pakhtakor', '1708235': 'Forish', '1708237': 'Yangiobod'}
    for k, name in names.items():
        if k not in shade:
            x, y = G["districts"][k]["at"]
            dx, dy = {"1708225": (-42, -8), "1708228": (26, 20), "1708220": (42, 22), "1708201": (-26, -20), "1708215": (34, 22), "1708237": (-6, 48)}.get(k, (0, 0))
            x, y = x + dx, y + dy
            labels += f'<text class="dn" x="{x}" y="{y+8}">{name}</text>'
    return (f'<p class="maptitle">Industrial land reported as available, hectares by district</p><svg class="choro" viewBox="0 0 {G["w"]} {G["h"]}" role="group" aria-label="Map of Jizzakh region districts">'
            f'<g class="none">{base}</g>{marks}<g class="lbl" aria-hidden="true">{labels}</g></svg>'
            '<ul class="scale"><li><span class="key k3"></span> 600 and more</li><li><span class="key k2"></span> 200 to 599</li><li><span class="key k1"></span> Under 200</li><li><span class="key k0"></span> No zone placed here</li></ul>'
            '<p class="legend">C, the Jizzakh free economic zone, is not on the map: the locations of its 5 sites are not verified.</p>'
            '<p class="legend">Each other zone is placed by the district in its name; plot boundaries are not shown. District lines are not official: © OpenStreetMap contributors (ODbL), with HDX and pdlpad data.</p>')
def ztable():
    rows = "".join(f'<tr id="zone-{z["id"]}"><th scope="row"><b>{z["id"]}</b><span>{e(z["name"])}<small>{e(z["type"])}</small></span></th><td>{ha(z["total"])}</td><td class="free">{ha(z["free"])}</td></tr>' for z in Z)
    return f'<table class="zones"><thead><tr><th scope="col">Zone</th><th scope="col">Total, ha</th><th scope="col">Reported available, ha</th></tr></thead><tbody>{rows}</tbody><tfoot><tr><th scope="row">All five</th><td>{ha(total)}</td><td>{ha(free)}</td></tr></tfoot></table>'
ZNOTE = f'<p class="meta">{src("brochure")}. A December 2025 report gives 118 ha for the Sharaf Rashidov zone, not 158. {src("infra")}</p>'

def table(head, rows, cls="data", plot=""):
    sc = lambda i: ' class="s"' if head[i] == "Source" else ""
    h = "".join(f'<th scope="col"{sc(i)}>{x}</th>' for i,x in enumerate(head))
    b = "".join("<tr>" + f'<th scope="row">{r[0]}</th>' + "".join(f'<td data-l="{e(head[i+1])}"{sc(i+1)}>{c}</td>' for i,c in enumerate(r[1:])) + "</tr>" for r in rows)
    plot = f' data-plot="{plot}"' if plot else ""
    return f'<table class="{cls}"{plot}><thead><tr>{h}</tr></thead><tbody>{b}</tbody></table>'

def mapblock(idx):
    items = "".join(f"<li data-i=\"{i}\"><span>{e(P[i][2])}</span><span>{P[i][0]:.2f}° N, {P[i][1]:.2f}° E</span></li>" for i in idx)
    return f'<div class="mapwrap" id="investor-map"><div id="map" role="region" aria-label="Map of investors, approximate locations"><p>The map needs a connection. Locations are listed below it.</p></div><ol class="coords">{items}</ol><p class="meta">Locations are approximate, mostly at town or district level. {src("gem")}</p></div>'

IND = load("indicators.json")
def numbers():
    return '<div class="nums">' + "".join(f'<div><b>{x["value"]}</b><h3>{x["label"]}</h3><p>{x["period"]}</p><p class="meta">{tag(x["status"])} {src(x["src"])}</p></div>' for x in IND) + '</div>'
def firms(lst, h="h2", filt=True):
    out = ""
    for x in lst:
        btn = f'<button type="button" data-p="{x["point"]}" data-n="{e(x["name"])}">Show on map</button>' if x["point"] is not None else '<span class="meta">No confirmed location</span>'
        out += (f'<li data-country="{e("|".join(x["countries"]))}" data-short="{e(x["short"])}" data-sector="{e(x["sector"])}" data-point="{"" if x["point"] is None else x["point"]}" data-status="{e(x["status"])}"><div><{h}>{e(x["name"])}</{h}><p>{e(x["what"])}</p>'
                f'<p class="meta">{tag(x["status"])} {e(x["from"])}. {e(x["sector"])}. {src(x["src"])}</p></div>{btn}</li>')
    return f'<ul class="firms">{out}</ul>'

TPL = "Name:\nCompany:\nCountry:\nEmail:\nProject:\nSector:\nInvestment range (USD):\nLand needed (ha):\nPower needed (MW):\nTiming:\nMessage:\n"
MAIL = f"mailto:{CONTACT}?subject={urllib.parse.quote('Investment enquiry: Jizzakh')}&body={urllib.parse.quote(TPL)}"

def page(slug, title, desc, body, maps=False):
    depth = slug.count("/") + 1 if slug else 0
    up = "../" * (depth + 1)
    home = "../" * depth or "./"
    href = lambda h: "../" * depth + h
    link = lambda s: href(f"{s}/")
    cur = lambda h: ' aria-current="page"' if h == f"{slug}/" else ""
    nav = "".join(f'<details{" class=\"on\"" if slug.split("/")[0] in on else ""}><summary>{n}</summary><ul>' + "".join(f'<li><a href="{href(h)}"{cur(h)}>{t}</a></li>' for h,t in items) + '</ul></details>' for n,on,items in NAV)
    url = f"{BASE}en/{slug + '/' if slug else ''}"
    leaf_css = f'<link rel="stylesheet" href="{up}assets/vendor/leaflet.css">' if maps else ""
    leaf_js = f'<script id="pts" type="application/json">{json.dumps(P)}</script><script src="{up}assets/vendor/leaflet.js"></script>' if maps else ""
    out = f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><link rel="icon" href="data:,"><script>document.documentElement.classList.add("js")</script><title>{e(title)}</title><meta name="description" content="{e(desc)}">
<link rel="canonical" href="{url}"><link rel="alternate" hreflang="en" href="{url}"><link rel="alternate" hreflang="x-default" href="{url}">
<meta property="og:type" content="website"><meta property="og:url" content="{url}"><meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}">
{leaf_css}<link rel="stylesheet" href="{up}assets/site.css?v={ver("site.css")}"></head>
<body{' class="keepsrc"' if slug.split("/")[0] in ("costs","calculators","invest","sources","market","car-parts","electrical","imports","feasibility","suppliers","exports") or slug.startswith("opportunities/") else ""}>
<a class="skip" href="#main">Skip to content</a>
<header><a class="brand" href="{home}">Invest in Jizzakh</a><span class="indep">Independent guide, not a government website</span>
<button type="button" class="menubtn" aria-expanded="false" aria-controls="nav">Menu</button><nav id="nav" aria-label="Main">{nav}</nav><a class="ask" href="{link('invest')}#enquiry">Investment enquiry</a></header>
<main id="main">
{body}
</main>
<footer><p><button type="button" class="srcbtn" hidden>Show sources</button></p><ul id="ui" hidden><li>Hide sources</li><li>Sort by</li><li>Original order</li><li>See zone details</li><li>Available land</li><li>Total land</li><li>Industrial land in total, hectares by district</li><li>Tap a district on the map for details.</li></ul><p>Invest in Jizzakh is an independent information site, not an official government website. It is not legal or investment advice. Information as of 1 January 2027.</p></footer>
{leaf_js}<script src="{up}assets/site.js?v={ver("site.js")}" onerror="document.documentElement.classList.remove('js')"></script>
</body></html>'''
    d = R/"en"/slug if slug else R/"en"
    d.mkdir(parents=True, exist_ok=True)
    (d/"index.html").write_text(out, encoding="utf-8")

def head(h1, lead): return f'<div class="pagehead"><h1>{h1}</h1><p class="lead">{lead}</p></div>'
WARN = f'<p class="warn">{tag("Unconfirmed")} The ministry brochure carries no date, and we have no verified list of individual plots. Confirm availability with the zone directorate.</p>'

OPP = load("opportunities.json")
ASOF = (2027, 0)   # year and month index of the last check; decree dates before it count as passed
def overdue(o):
    m, y = o["date"].split()
    return (int(y), "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split().index(m)) < ASOF
def money(x): return f"{x:,.1f}".removesuffix(".0") if x is not None else "Not stated"
def sec_of(o): return OPP["sectors"][o["sector"]][0]
def dis_of(o): return OPP["districts"][o["district"]][0]
def otable(items, prefix, filterable=False):
    rows = ""
    for o in items:
        c = o["cost"]
        size = "" if c is None else ("small" if c < 10 else "mid" if c <= 50 else "large")
        attrs = f' data-sector="{o["sector"]}" data-district="{o["district"]}" data-size="{size or "none"}" data-class="{o["class"]}" data-cost="{c if c is not None else -1}" data-jobs="{o["jobs"] if o["jobs"] is not None else -1}"' if filterable else ""
        rows += (f'<tr{attrs}><th scope="row"><a href="{prefix}{o["id"].lower()}/">{e(o["title"][0])}</a><div class="pid">{o["id"]}</div></th><td data-l="Sector">{sec_of(o)}</td><td data-l="District">{dis_of(o)}</td>'
                 f'<td data-l="Cost, USD million">{money(c)}</td><td data-l="Classification">{tag(o["class"])}</td></tr>')
    return f'<table class="data opps"><thead><tr><th scope="col">Project</th><th scope="col">Sector</th><th scope="col">District</th><th scope="col">Cost, USD million</th><th scope="col">Classification</th></tr></thead><tbody>{rows}</tbody></table>'
FEATURED = [next(o for o in OPP["items"] if o["id"] == i) for i in ("JZ-S52","JZ-M22","JZ-M9","JZ-M27","JZ-S49","JZ-S11")]

# ---------- home
def why_row(h, text, check, link, label):
    return f'<div class="sec"><h3>{h}</h3><p>{text}</p><p class="meta">{check}<br><a href="{link}">{label}</a></p></div>'
WHY = lambda p: (
 why_row("Industry is growing", f"Industrial output rose 13.1% in January to September 2026, the fastest among Uzbekistan's regions. {src('ind26')}", "Check which branches and firms drove the rise.", p+"why/#numbers", "See the figures") +
 why_row("Vehicle assembly is here", f"BYD and ADM Jizzakh assemble vehicles in the region. {src('byd','adm')}", "Check what they will buy from local suppliers.", p+"sectors/#auto", "Auto and EV parts") +
 why_row("Between Tashkent and Samarkand", f"Jizzakh city is 180 km from Tashkent and 90 km from Samarkand. {src('loc')}", "Uzbekistan is landlocked: price freight to your market.", p+"why/#transport", "Transport") +
 why_row("New power capacity", f"Solar plants by Huadian and Masdar and a gas power plant by Cengiz operate in the region. {src('hua','infra','cenlive')}", "Capacity at your plot is not published.", p+"land/", "Land and zones"))
page("", "Invest in Jizzakh: sectors, sites and operating costs (independent guide)",
 "Independent guide to investing in Jizzakh region, Uzbekistan: regional figures, sectors, industrial sites, operating costs and contacts, with sources.",
f'''<section class="top hero"><div class="intro"><h1>Invest in Jizzakh</h1>
  <p class="lead">Compare sectors, industrial sites and operating costs in Jizzakh region, Uzbekistan.</p>
  <ul class="routes"><li><a href="opportunities/">Explore opportunities</a></li><li><a href="map/">Open the investment map</a></li><li><a href="calculators/#loc">Compare operating costs</a></li></ul>
  <p><a href="invest/#contacts">Contact investment representatives</a></p></div>
 <div class="plan" id="numbers"><h2>Jizzakh in numbers</h2>{numbers()}<p><a href="economy/">Economy since 2015</a></p></div></section>
<section class="white"><h2>Projects listed for the region</h2><p class="meta">Announced projects, not offers open to investors. Six of them, chosen by us.</p>{otable(FEATURED, "opportunities/")}<p><a href="opportunities/">All projects and filters</a> · <a href="map/">Investment map</a></p></section>
<section><h2>Why Jizzakh</h2>{WHY("")}<p><a href="why/#limits">Limits to check before you decide</a></p></section>
<section class="figures two" aria-label="Investment targets">
 <div class="goal"><b>$6.3bn</b><p>Foreign investment the region aims to attract in 2027</p><p class="meta">{tag("Target")} {src("reg")}</p></div>
 <div class="goal"><b>80</b><p>Projects planned for 2027, worth about $455m, with 18,800 jobs. A separate list from the $6.3bn target.</p><p class="meta">{tag("Planned")} {src("reg")}</p></div></section>
<section class="white"><h2>Three sectors to look at first</h2><p class="meta">Our analytical suggestion, not an official list.</p>
 <div class="sec"><h3>Auto and EV parts</h3><p>BYD and ADM Jizzakh assemble vehicles in the region.</p><p><a href="sectors/#auto">What to check first</a></p></div>
 <div class="sec"><h3>Agro-processing</h3><p>7,000 ha of new orchards and vineyards are planned for 2027. {src("reg")}</p><p><a href="sectors/#agro">What to check first</a></p></div>
 <div class="sec"><h3>Electrical equipment and renewables</h3><p>Solar plants by Huadian and Masdar and a gas power plant by Cengiz operate in the region.</p><p><a href="sectors/#energy">What to check first</a></p></div></section>
<section class="here"><div><h2>Companies operating in Jizzakh</h2>{firms([x for x in I if x["status"]=="Operating"], "h3")}<p><a href="investors/">All investors and planned projects</a></p></div>{mapblock([0,1,2,3,4])}</section>
<section class="white"><h2>Operating costs</h2>{table(["Item","Value","Source"],[["Average monthly wage, Jizzakh","5.51 million soum",src("wage")],["Business electricity, base tariff, per kWh","1,100 soum",src("tar")],["Business natural gas, per m³","2,000 soum",src("tar")]])}<p><a href="costs/">All costs, taxes and incentives</a></p></section>
<section><h2>Investor resources</h2><ul class="res"><li><a href="invest/">Steps, documents and visas</a></li><li><a href="why/">Regional profile</a></li><li><a href="economy/">Economy since 2015</a></li><li><a href="sectors/">Sector notes</a></li><li><a href="land/">Industrial zone information</a></li><li><a href="sources/">Method and sources</a></li></ul></section>
<section class="askbox"><div><h2>Ask a question</h2><p>Send your sector, land and power needs to the Jizzakh free economic zone directorate. This site stores nothing, and we cannot guarantee a reply.</p></div>
 <div><p class="actions"><a class="btn" href="invest/#enquiry">Write an enquiry</a></p><p><a href="tel:+998722215303">{PHONE}</a><br>{CONTACT}</p></div></section>''', maps=True)

# ---------- why
page("why", "Why Jizzakh: regional figures, strengths and limits", "Jizzakh region's economy in figures, the evidence for investing there, workforce, transport and the limits to check.",
head("Why Jizzakh", "The evidence for the region, and what it does not yet show.") +
f'''<section id="overview"><h2>The case in brief</h2>{WHY("../")}</section>
<section class="white" id="numbers"><h2>Region in numbers</h2>{numbers()}
<h3>Definitions</h3>{table(["Indicator","What it measures"],[[x["label"], x["def"]] for x in IND])}
<p>Industry rose from 9.1% to 18.8% of gross regional product; the source gives no start and end years. {src("pres")}</p></section>
<section id="workforce"><h2>Workforce</h2><ul><li>Average monthly wage of 5.51 million soum in January to September 2026. {src("wage")}</li><li>Jizzakh Polytechnic's engineering faculty trains about 300 specialists a year. {src("infra")}</li></ul><p class="warn">Labour force, vocational enrolment and skills by district are not yet collected here.</p></section>
<section class="white" id="transport"><h2>Transport</h2>{table(["Route","Distance","Source"],[["Jizzakh city to Tashkent","180 km",src("loc")],["Jizzakh city to Samarkand","90 km",src("loc")]])}<p class="warn">Rail sidings, freight terminals, transit times and border crossing costs are not yet collected here.</p></section>
<section id="limits"><h2>Limits to check</h2><ul>
<li>Only 6.0 ha is reported available in the Jizzakh free economic zone.</li>
<li>Most reported available land is in small industrial zones, which may not carry zone tax relief.</li>
<li>Power, gas and water capacity by plot is not published.</li>
<li>Uzbekistan is landlocked, so exports cross at least one other country.</li>
<li>No water-use tax relief is given to new participants.</li></ul></section>''')

# ---------- land
page("land", "Land and industrial zones in Jizzakh: reported available land by zone", "Total and reported available land in five economic and industrial zones of Jizzakh region, how plots are allocated, and what is planned.",
head("Land and zones", f"The five zones list <strong>{ha(free)} of {ha(total)} hectares</strong> as reported available. Current availability requires confirmation. Only {ha(Z[2]['free'])} ha of that is in the Jizzakh free economic zone.") +
f'''<section class="split"><div class="plan">{choropleth()}{ztable()}{ZNOTE}</div><div>{WARN}
<h2>Zone or industrial zone?</h2><p>A free economic zone participant can get tax and customs relief that depends on the amount invested. Do not assume the small industrial zones carry the same relief: ask which regime applies to the plot. <a href="../costs/#incentives">See incentives</a>.</p>
<h2>Where exactly?</h2><p>We have no verified coordinates or plot boundaries for these zones. The map above places them by district name only.</p>
<h2>Utilities at the plot</h2><p>Power, gas and water capacity by plot: <strong>not published, ask the directorate</strong>.</p></div></section>
<section class="white"><h2>How a zone plot is allocated</h2><ol class="steps">
<li>Submit an application and a feasibility study to the zone directorate.</li><li>The directorate reviews the project and puts the land plot up for auction.</li><li>Take part in the auction.</li><li>Sign the investment agreement and the lease with the directorate.</li><li>Receive the zone participant certificate.</li></ol>
<p class="meta">{src("brochure")}.</p>
<p>Foreign investors cannot own land but can get use rights, including by lease. Since 1 May 2026, foreigners cannot lease agricultural land directly. {src("faq")}</p></section>
<section id="egizbulak"><h2>Planned zone for nuclear plant suppliers</h2><p>The zone is meant to supply the nuclear power plant being built in Forish district, about 25 km away. The plant is expected to need about $2.2 billion of construction materials, and the plan is to make 70 new products in the zone. {src("egi","egi2")}</p><p>Firms in the zone are to get separate tax and customs terms. The draft decision was due by the end of 2026. On 1 January 2027 we found no adopted text, no rates and no opening date, so do not count on this relief yet. {src("egi3")}</p><p>Cost of land, utilities and the application procedure: <strong>not published</strong>.</p></section>
<section class="white"><h2>Announced, not yet available</h2>{table(["Site","What was announced","Status","Source"],[
["Egizbulak, Forish district","200 ha special industrial zone for construction materials and equipment",tag("Planned"),src("egi","egi2")],
["Zomin district","600 ha industrial zone with Vietnamese partners, about $1bn and 3,000 jobs",tag("Planned"),src("reg")],
["Jizzakh Technopark","10,000 m² for automotive-sector firms on favourable terms",tag("Planned"),src("infra")],
["Sharaf Rashidov zone","Ready-to-use buildings for projects",tag("Planned"),src("infra")]])}</section>''')

# ---------- investors
opts = lambda k: "".join(f'<option value="{e(v)}">{e(v)}</option>' for v in sorted({v for x in I for v in (x[k] if isinstance(x[k], list) else [x[k]])}))
page("investors", "Foreign investors in Jizzakh: operating and planned", "Who invests in Jizzakh region, by country, sector and status, with sources and approximate locations.",
head("Investors", "Operating plants and planned projects. The list is not complete, and company figures need company confirmation.") +
f'''<section class="here"><div>
<form class="filters" id="filters" hidden><label>Country<select name="country"><option value="">All</option>{opts("countries")}</select></label><label>Sector<select name="sector"><option value="">All</option>{opts("sector")}</select></label><label>Status<select name="status"><option value="">All</option>{opts("status")}</select></label></form>
<p class="meta" id="count" role="status"></p>{firms(I)}</div>{mapblock(range(len(P)))}</section>
<section class="white" id="voices"><h2>What companies say</h2><div class="quotes">
<figure><blockquote><p>BYD “will increase its investment in Uzbekistan and introduce the latest technologies and new models”.</p></blockquote><figcaption><p class="meta">He Zhiqi, Executive Vice President, BYD, December 2026. {src("bydq")}</p></figcaption></figure>
<figure><blockquote><p>“For miles around there was only open desert.”</p></blockquote><figcaption><p class="meta">Li Wenming, general manager of Mingyuan, on the early days of construction (translated from Chinese). {src("myq")}</p></figcaption></figure></div></section>
<section id="media"><h2>Video and photo reports</h2><ul>
<li><a href="https://uza.uz/en/posts/uzbekistan-china-cooperation-in-the-automotive-sector-is-expanding-video_751627" target="_blank" rel="noopener">UzA: cooperation with China in the automotive sector, with video (August 2025)</a></li>
<li><a href="https://www.uzdaily.uz/en/byd-plant-in-uzbekistan-plans-to-raise-output-to-500000-cars/" target="_blank" rel="noopener">UzDaily: the BYD plant and its expansion plans, with video (October 2026)</a></li>
<li><a href="https://kun.uz/news/2026/09/01/ozbekistonda-yigilgan-bydlar-sifati-xitoydagidekmi-zavod-ichidan-reportaj" target="_blank" rel="noopener">Kun.uz: inside the BYD plant, in Uzbek, labelled as paid content (September 2026)</a></li></ul></section>''', maps=True)

# ---------- opportunities
def options(pairs): return '<option value="">All</option>' + "".join(f'<option value="{v}">{t}</option>' for v,t in pairs)
def select(name, label, pairs): return f'<label>{label}<select name="{name}">{options(pairs)}</select></label>'
used = lambda key, table_: [(k, v[0]) for k,v in OPP[table_].items() if any(o[key] == k for o in OPP["items"])]
CLASSES = [("Officially advertised investment project","An institution invites investors to this project."),("Confirmed investment opportunity seeking a partner","The owner has confirmed that a partner is wanted."),("Private-sector partnership opportunity","A company offers a partnership."),("Announced project","Named by a decree or public announcement. Openness to new partners is not stated."),("Under implementation","Work has been reported as under way."),("Independently identified market opportunity","Our own analysis, not a project."),("Preliminary research concept","An idea still to be tested.")]
count = lambda name: sum(1 for o in OPP["items"] if name.startswith(o["class"]))
DEC = [o for o in OPP["items"] if o["src"] == "pq35"]
DECREE, LATE = len(DEC), sum(overdue(o) for o in DEC)
STAGES = "".join(f'<div><b>{n}</b><h3>{h}</h3><p>{t}</p></div>' for h,n,t in [
 ("Open to new investors", sum(1 for o in OPP["items"] if o["class"] in ("Officially advertised", "Confirmed")), "The owner or an institution has confirmed that a partner is wanted. None so far."),
 ("Under development", sum(1 for o in OPP["items"] if o["class"] == "Under implementation"), "Work has been reported as under way."),
 ("Announced projects", sum(1 for o in OPP["items"] if o["class"] == "Announced"), "Named in a decree or an announcement. Progress is not verified.")])
page("opportunities", "Investment projects in Jizzakh: announced and under implementation", "Projects listed for Jizzakh region by decree PQ-35 and recent announcements, with sector, district, cost and source. Not offers to invest.",
head("Opportunities", "Projects named for Jizzakh in a presidential decree or a recent announcement. None is confirmed as open to new investors: ask before you plan around one.") +
f'''<section id="stages"><h2>Where the projects stand</h2><div class="stages">{STAGES}</div><p class="warn">{LATE} of the {DECREE} decree projects were due to be commissioned by the end of 2026. We found no report that clearly confirms any of them is operating.</p></section>
<section id="reports"><h2>What public reports say</h2><p>We searched news and official sites for all {len(OPP["items"])} projects on 1 January 2027 and found reports for {sum(1 for o in OPP["items"] if o["report"])}. Some may concern a different plant; the text says so. Nothing was found for the other {sum(1 for o in OPP["items"] if not o["report"])}.</p>{table(["Project","What was reported","Source"],[[f'<a href="{o["id"].lower()}/">{e(o["title"][0])}</a>', e(o["report"][0]), src(*o["report_src"])] for o in OPP["items"] if o["report"]])}</section>
<section class="white"><h2>All listed projects</h2><p>Decree PQ-35 of 30 January 2026 lists 99 projects for 2026 and 2027, worth about $2.56 billion, with 25,142 planned jobs. We show a selection of the larger or more specific ones, plus newer announcements. {src("pq35")}</p>
<p><a href="pq35/">See all 99 decree projects by district</a></p>
<form id="filters" class="filters" hidden><label>Search<input type="search" name="q"></label>
{select("sector","Sector",used("sector","sectors"))}{select("district","District",used("district","districts"))}
{select("size","Cost",[("small","Under USD 10 million"),("mid","USD 10 to 50 million"),("large","Over USD 50 million"),("none","Not stated")])}
{select("class","Classification",[("Announced","Announced project"),("Under implementation","Under implementation")])}
<label>Sort by<select name="sort"><option value="">Listed order</option><option value="cost">Highest cost</option><option value="jobs">Most jobs</option></select></label>
<button type="reset">Reset filters</button></form><p id="count" role="status"></p>
{otable(OPP["items"], "", True)}</section>
<section id="classes"><h2>How we classify</h2>{table(["Class","Meaning","Records"],[[n,m,str(count(n))] for n,m in CLASSES])}
<p class="meta">We have no source for infrastructure at these sites or for partnership terms, so there are no filters for them. Each record rests on a single source.</p></section>''')

# ---------- all decree projects
DECR = load("decree.json")
def usd(k): 
    v = k / 1000
    return f"{v:,.1f}".removesuffix(".0") if v >= 1 or v == 0 else f"{v:.3f}".rstrip("0")
ITEMS = DECR["items"]
BRIEF = {o["id"] for o in OPP["items"] if o["src"] == "pq35"}
past = sum((int(x["date"][4:]), "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split().index(x["date"][:3])) < ASOF for x in ITEMS)
total = lambda xs, key: sum(x[key] for x in xs)
groups = sorted(((k, [x for x in ITEMS if x["district"] == k]) for k in DECR["districts"]), key=lambda g: -total(g[1], "cost_usd_k"))
dname = lambda k: DECR["districts"][k][0]
drows = [[dname(k), str(len(xs)), usd(total(xs, "cost_usd_k")), usd(total(xs, "foreign_usd_k")), f'{total(xs, "jobs"):,}'] for k, xs in groups]
arows = ""
for x in ITEMS:
    name = e(x["title"][0])
    if x["id"] in BRIEF: name = f'<a href="../{x["id"].lower()}/">{name}</a>'
    arows += (f'<tr data-district="{x["district"]}" data-cost="{x["cost_usd_k"]:.0f}" data-jobs="{x["jobs"]}"><th scope="row">{name}<div class="pid">{x["id"]} · {e(x["mahalla"][0])}</div></th>'
              f'<td data-l="District">{dname(x["district"])}</td><td data-l="Cost, USD million">{usd(x["cost_usd_k"]) if x["cost_usd_k"] else "Not stated"}</td>'
              f'<td data-l="Foreign investment, USD million">{usd(x["foreign_usd_k"])}</td><td data-l="Planned jobs">{x["jobs"]:,}</td><td data-l="Decree date">{x["date"]}</td></tr>')
big = max(ITEMS, key=lambda x: x["jobs"])
page("opportunities/pq35", "All 99 Jizzakh projects in decree PQ-35", "Every project in Annex 1 of decree PQ-35 for Jizzakh region: district, cost, planned foreign investment, jobs and commissioning date.",
head("All 99 decree projects", "Every project in Annex 1 of decree PQ-35 for 2026 and 2027. These are plans in a decree, not offers to invest.") +
f'''<section class="white"><p><a href="../">All projects</a></p><p>The annex plans ${total(ITEMS, "cost_usd_k")/1e6:,.2f} billion of investment, of which ${total(ITEMS, "foreign_usd_k")/1e6:,.2f} billion is foreign, and {total(ITEMS, "jobs"):,} jobs. It does not name the investors. {src("pq35")}</p>
<p class="warn">{past} of the 99 projects had a commissioning date before January 2027. We have searched for reports only on the {len(BRIEF)} projects that have a brief, and have not checked the other {99 - len(BRIEF)}.</p></section>
<section><h2>By district</h2>{table(["District", "Projects", "Cost, USD million", "Foreign investment, USD million", "Planned jobs"], drows)}
<p class="meta">One project, a cotton and textile cluster in Zarbdor, accounts for {big["jobs"]:,} of the planned jobs.</p></section>
<section class="white"><h2>Project list</h2><form id="filters" class="filters" hidden><label>Search<input type="search" name="q"></label>
{select("district", "District", [(k, dname(k)) for k, _ in groups])}
<label>Sort by<select name="sort"><option value="">Decree order</option><option value="cost">Highest cost</option><option value="jobs">Most jobs</option></select></label>
<button type="reset">Reset filters</button></form><p id="count" role="status"></p>
<table class="data opps"><thead><tr><th scope="col">Project</th><th scope="col">District</th><th scope="col">Cost, USD million</th><th scope="col">Foreign investment, USD million</th><th scope="col">Planned jobs</th><th scope="col">Decree date</th></tr></thead><tbody>{arows}</tbody></table></section>
<section><h2>Before you use these figures</h2><ul><li>Project names are translated from the Uzbek text of the decree. The translation is ours.</li><li>The decree shows no cost for two projects (JZ-S33 and JZ-S58), and some costs are very small for the jobs planned. We show them as printed.</li><li>JZ-M26 and JZ-M29, and JZ-S30 and JZ-S34, have similar names in the same mahalla. We cannot tell whether they are separate projects.</li><li>The district rows match the subtotals in the decree. The total cost is USD 2,000 higher than the printed total because of rounding.</li></ul></section>''')

MISSING = ["Whether a new partner is wanted, and on what terms","Market size, demand, imports, exports and buyers","Existing competitors and raw material supply","Land, electricity, water and gas requirements","Eligibility for incentives","Environmental permits and commercial risks"]
for o in OPP["items"]:
    rows = [["Identifier", o["id"]], ["Classification", tag(o["class"])], ["Sector", sec_of(o)], ["District", dis_of(o)]]
    if o["mahalla"]: rows.append(["Mahalla (neighbourhood)", o["mahalla"][0]])
    rows.append(["Cost, USD million", money(o["cost"])])
    if o["capacity"]: rows.append(["Planned capacity", o["capacity"][0]])
    rows.append(["Planned jobs", f'{o["jobs"]:,}' if o["jobs"] is not None else "Not stated"])
    if o["date"]: rows.append([o["date_label"], o["date"]])
    rows.append(["Source", src(o["src"])]); rows.append(["Last checked", "1 January 2027"])
    rep = (f'<p>{e(o["report"][0])}</p><p class="meta">{src(*o["report_src"])}</p>' if o["report"] else
           "<p>We searched news and official sites on 1 January 2027 and found no report on this project.</p>" if o["searched"] else "<p>We have not yet searched for reports on this project.</p>")
    note = f'<p>{e(o["note"][0])}</p>' if o["note"] else ""
    warn = ""
    if o["src"] == "pq35":
        warn = '<p class="warn">The date is when the decree expects the project to be commissioned, not when construction starts. ' + ("It has passed, and we have not verified whether the project is operating.</p>" if overdue(o) else "We have not verified progress.</p>")
    page("opportunities/" + o["id"].lower(), o["title"][0], "Project brief with classification, district, cost and source. Not an offer to invest.",
    head(e(o["title"][0]), "A project brief from public sources. It is not an offer to invest.") +
    f'''<section class="white"><p><a href="../">All projects</a> <button type="button" class="printbtn" hidden>Print or save as PDF</button></p>{note}{warn}{table(["Item","Detail"], rows)}</section>
<section><h2>What public reports say</h2>{rep}</section>
<section class="white"><h2>Not stated in the decree or announcement</h2><ul>{"".join(f"<li>{x}</li>" for x in MISSING)}</ul><p><a class="btn" href="../../invest/?project={o["id"]}#enquiry">Ask about this project</a></p></section>''')

# ---------- economy
REG = load("regional.json")
def bars(title, vals, dec):
    top = max(vals); out = ""
    for i,(y,v) in enumerate(zip(REG["years"], vals)):
        h = max(2, v/top*110); x = 4 + i*32
        out += f'<rect x="{x}" y="{132-h:.0f}" width="26" height="{h:.0f}"/><text x="{x+13}" y="{127-h:.0f}">{v:,.{dec}f}</text><text x="{x+13}" y="146">{y}</text>'
    return f'<figure class="chart"><figcaption>{title}</figcaption><svg viewBox="0 0 360 150" role="img" aria-label="{title}">{out}</svg></figure>'
J = REG["regions"]["jizzakh"]
def yearly():
    rows = [[str(y), f'{J["grp"][i]/1000:.1f}', f'{J["growth"][i]-100:.1f}', "Not published" if J["wage"][i] is None else f'{J["wage"][i]/1e6:.2f}', f'{J["investment"][i]/1000:.1f}', f'{J["exports"][i]:.1f}'] for i,y in enumerate(REG["years"])]
    return table(["Year","Regional product, trillion soum","Real growth, %","Average monthly wage, million soum","Fixed investment, trillion soum","Exports, USD million"], rows, plot="cols")
def compare():
    keys = ["jizzakh","syrdarya","samarkand","navoi","uzbekistan"]; v = [REG["regions"][k] for k in keys]
    last = lambda r,k: r[k][-1] if isinstance(r[k], list) else r[k]
    row = lambda label, fn, dec: [label] + [f"{fn(r):,.{dec}f}" for r in v]
    return table(["Measure, 2025"] + [r["name"] for r in v], [
        row("Real growth, %", lambda r: last(r,"growth")-100, 1),
        row("Regional product per person, million soum", lambda r: last(r,"grp")/last(r,"population"), 1),
        row("Average monthly wage, million soum", lambda r: last(r,"wage")/1e6, 2),
        row("Fixed investment per person, million soum", lambda r: last(r,"investment")/last(r,"population"), 1),
        row("Exports per person, USD", lambda r: last(r,"exports")*1000/last(r,"population"), 0)], plot="rows")
page("economy", "Jizzakh economy since 2015: official figures and comparison", "Regional product, growth, wages, investment and exports of Jizzakh region since 2015, compared with neighbouring regions and Uzbekistan.",
head("Economy", "Official yearly figures for Jizzakh region, and how it compares with its neighbours.") +
f'''<section class="white"><div class="charts">{bars("Real growth, %", [g-100 for g in J["growth"]], 1)}{bars("Fixed investment, trillion soum", [x/1000 for x in J["investment"]], 1)}{bars("Exports, USD million", J["exports"], 0)}</div></section>
<section><h2>Year by year</h2>{yearly()}<p class="meta">Money values are in current prices, so they include inflation. Figures from 2017 were revised after the census, so do not compare them directly with 2015 and 2016. {src("sgrp","sgrowth","swage","sinv","sexp")}</p></section>
<section class="white" id="compare"><h2>Compared with neighbours</h2><p>In 2025 Jizzakh grew slightly faster than the country and invested more per person. Its output per person, average wage and exports per person were below the national figures.</p>{compare()}
<p class="meta">Per-person values are our calculation, using population at the start of 2025. Navoi is a mining region, so its values are unusually high. A lower wage can mean lower labour costs and also lower productivity. The population series differs from the census-based figure on the home page. {src("sgrp","sgrowth","swage","sinv","sexp","spop")}</p></section>''')

# ---------- investment map
DT = {k: v[0] for k, v in load("districts_text.json").items()}
DSTAT = load("district_stats.json")
DECR0 = load("decree.json")
ZD = {"A":"gallaorol","B":"zomin","D":"rash","E":"zomin"}
def dstats(k):
    xs = [x for x in DECR0["items"] if x["district"] == k]; s = DSTAT[k]; zs = [z for z in Z if ZD.get(z["id"]) == k]
    return {"items": xs, "zones": zs, "code": s["code"], "name": DECR0["districts"][k][0], "pop": s["pop2026"], "chg": (s["pop2026"]/s["pop2021"]-1)*100,
            "n": len(xs), "inv": sum(x["cost_usd_k"] for x in xs)/1000, "jobs": sum(x["jobs"] for x in xs), "land": sum(z["free"] for z in zs) if zs else None}
def dtitle(k): return DECR0["districts"][k][0] + ("" if k == "city" else " district")
def drowsof(d): return [[DT["pop"], f'{d["pop"]:,.1f}'], [DT["chg"], f'{d["chg"]:+.0f}%'], [DT["n"], str(d["n"])], [DT["inv"], f'{d["inv"]:,.1f}'], [DT["jobs"], f'{d["jobs"]:,}'], [DT["land"], DT["nozone"] if d["land"] is None else f'{d["land"]:,.1f}']]
def dcards():
    out = ""
    for k in DECR0["districts"]:
        d = dstats(k)
        dl = "".join(f"<div><dt>{a}</dt><dd>{b}</dd></div>" for a, b in drowsof(d))
        land = "" if d["land"] is None else d["land"]
        out += f'<li data-k="{d["code"]}" data-pop="{d["pop"]}" data-n="{d["n"]}" data-inv="{d["inv"]:.1f}" data-jobs="{d["jobs"]}" data-land="{land}"><h3>{dtitle(k)}</h3><dl>{dl}</dl><p><a class="btn" href="../districts/{k}/">{DT["open"]}</a></p></li>'
    return f'<ul id="dcards" hidden>{out}</ul>'
DIST = {"1708401":"Jizzakh city","1708201":"Arnasoy","1708204":"Bakhmal","1708209":"Gallaorol","1708212":"Sharaf Rashidov","1708215":"Dustlik","1708218":"Zomin","1708220":"Zarbdor","1708223":"Mirzachul","1708225":"Zafarobod","1708228":"Pakhtakor","1708235":"Forish","1708237":"Yangiobod"}
OKEY = {"city":"1708401","rash":"1708212","zomin":"1708218","forish":"1708235","gallaorol":"1708209","zarbdor":"1708220","dustlik":"1708215","arnasoy":"1708201","mirza":"1708223","pakhta":"1708228"}
PDIST = {0:"1708401",1:"1708225",2:"1708235",3:"1708209",4:"1708212"}
ISEC = {"Automotive":"auto","Building materials and glass":"mat","Energy and utilities":"energy"}
SNAME = {k:v[0] for k,v in OPP["sectors"].items()}
def mapitem(layer, title, href, dist, sector, status, precision, latlng=None, pid=""):
    at = f' data-at="{latlng[0]},{latlng[1]}"' if latlng else ""
    link = f'<a href="{href}">{title}</a>' if href else title
    kind = {"zone":"Industrial or free zone","inv":"Investor","opp":"Listed project"}[layer]
    return (f'<li data-layer="{layer}" data-district="{dist or ""}" data-sector="{sector}" data-status="{status}"{at}><div class="t">{link}</div>'
            f'{chr(60)}div>{kind}</div>{pid and chr(60) + "div class=pid>" + pid + chr(60) + "/div>"}<div>{DIST.get(dist, "Not stated")}</div><div class="meta">{precision}</div></li>')
def mapitems():
    out = ""
    for z in Z:
        d = {"A":"1708209","B":"1708218","D":"1708212","E":"1708218"}.get(z["id"])
        out += mapitem("zone", e(z["name"]), f'../land/#zone-{z["id"]}', d, "", "", "District-level approximation" if d else "Location unavailable")
    for x in I:
        p = x["point"]
        prec = "Location unavailable" if p is None else "Approximate facility location" if p == 4 else "Municipality-level approximation" if p == 0 else "District-level approximation"
        out += mapitem("inv", e(x["name"]), "../investors/", PDIST.get(p) if p is not None else None, ISEC.get(x["sector"], ""), x["status"], prec, None if p is None else P[p][:2])
    for o in OPP["items"]:
        d = OKEY.get(o["district"])
        out += mapitem("opp", e(o["title"][0]), f'../opportunities/{o["id"].lower()}/', d, o["sector"], o["class"], "District-level approximation" if d else "Location unavailable", pid=o["id"])
    return out
def options(pairs, first): return f'<option value="">{first}</option>' + "".join(f'<option value="{k}">{v}</option>' for k,v in pairs)
STATUSES = sorted({x["status"] for x in I} | {o["class"] for o in OPP["items"]})
page("map", "Investment map of Jizzakh region: zones, investors and projects", "Interactive map of Jizzakh region with industrial zones, existing investors and listed projects by district.",
head("Investment map", "Zones, investors and listed projects by district. Tap a district to see what is there.") +
f'''<section class="white imap"><form id="mapf"><label>Search<input type="search" name="q"></label>
<label>District<select name="district">{options(DIST.items(), "All districts")}</select></label>
<label>Sector<select name="sector">{options(SNAME.items(), "All sectors")}</select></label>
<label>Status<select name="status">{options([(x,x) for x in STATUSES], "Any status")}</select></label>
<label>{DT["colour"]}<select name="metric"><option value="">{DT["c0"]}</option><option value="pop">{DT["cpop"]}</option><option value="inv">{DT["cinv"]}</option><option value="jobs">{DT["jobs"]}</option><option value="n">{DT["n"]}</option><option value="land">{DT["cland"]}</option></select></label>
<fieldset><legend>Layers</legend><label><input type="checkbox" name="bounds" checked><span>District boundaries</span></label><label><input type="checkbox" name="zone" checked><i class="mk zone"></i><span>Industrial zones</span></label><label><input type="checkbox" name="inv" checked><i class="mk inv"></i><span>Investors</span></label><label><input type="checkbox" name="opp" checked><i class="mk opp"></i><span>Listed projects</span></label></fieldset></form>
<div class="mapcols"><div><p class="maptools"><button type="button" id="mreset">{DT["reset"]}</button><button type="button" id="mbig" aria-pressed="false">{DT["big"]}</button><span id="msmall" hidden>{DT["small"]}</span></p><div id="imap" role="region" aria-label="Investment map"><p>The map needs JavaScript. Everything on it is in the list.</p></div>
<ul id="mlegend" class="scale" hidden></ul><div id="dcard" role="status"><p>{DT["tap"]}</p></div>{dcards()}
<p class="meta">Markers show a district or town, not a plot. District lines are not official: © OpenStreetMap contributors (ODbL), HDX, pdlpad. Roads, railways and airports appear on the background map. Power, water and gas networks are not mapped here.</p></div>
<div><p class="meta" id="mapn" role="status"></p><span id="showon" hidden>Show on map</span><ul class="mlist">{mapitems()}</ul></div></div></section>''', maps=True)
out = R/"en"/"map"/"index.html"
out.write_text(out.read_text(encoding="utf-8").replace('<script id="pts"', f'<script id="geo" type="application/json">{(R/"data"/"districts.geo.json").read_text()}</script><script id="pts"').replace('</body>', f'<script src="../../assets/map.js?v={ver("map.js")}"></script></body>'), encoding="utf-8")

# ---------- district profiles
order = sorted(DECR0["districts"], key=lambda k: -dstats(k)["pop"])
page("districts", DT["h"], DT["lead"], head(DT["h"], DT["lead"]) +
f'''<section class="white">{table(["District", DT["pop"], DT["n"], DT["inv"], DT["jobs"], DT["land"]], [[f'<a href="{k}/">{dname(k)}</a>', f'{d["pop"]:,.1f}', str(d["n"]), f'{d["inv"]:,.1f}', f'{d["jobs"]:,}', DT["nozone"] if d["land"] is None else f'{d["land"]:,.1f}'] for k in order for d in [dstats(k)]])}
<p class="meta">{DT["note"]}</p><p class="meta">{src("spop", "pq35")}</p><p><a href="../map/">{DT["onmap"]}</a></p></section>''')
for k in DECR0["districts"]:
    d = dstats(k)
    plist = table(["Project", "Cost, USD million", "Planned jobs", "Decree date"], [[(f'<a href="../../opportunities/{x["id"].lower()}/">{e(x["title"][0])}</a>' if x["id"] in BRIEF else e(x["title"][0])) + f'<div class="pid">{x["id"]} · {e(x["mahalla"][0])}</div>', usd(x["cost_usd_k"]) if x["cost_usd_k"] else "Not stated", f'{x["jobs"]:,}', x["date"]] for x in sorted(d["items"], key=lambda x: -x["cost_usd_k"])])
    zt = table(["Zone", "Total, ha", "Reported available, ha"], [[f'<a href="../../land/#zone-{z["id"]}">{e(z["name"])}</a>', ha(z["total"]), ha(z["free"])] for z in d["zones"]]) + f'<p class="meta">{src("brochure")}</p>' if d["zones"] else f'<p>{DT["znone"]}</p>'
    here = [x for x in I if x["point"] is not None and PDIST.get(x["point"]) == d["code"]]
    inv = "<ul>" + "".join(f'<li><b>{e(x["name"])}</b><p>{x["what"]}</p><p class="meta">{src(x["src"])}</p></li>' for x in here) + "</ul>" if here else f'<p>{DT["invnone"]}</p>'
    page("districts/" + k, dtitle(k), DT["lead"], head(dtitle(k), DT["lead"]) +
    f'''<section class="white"><p><a href="../">{DT["all"]}</a></p><p><a href="../../map/?district={d["code"]}">{DT["onmap"]}</a></p><h2>{DT["key"]}</h2><dl class="kf">{"".join(f"<div><dt>{a}</dt><dd>{b}</dd></div>" for a, b in drowsof(d))}</dl><p class="meta">{DT["note"]}</p><p class="meta">{src("spop", "pq35")}</p></section>
<section><h2>{DT["zones"]}</h2>{zt}</section>
<section class="white"><h2>{DT["invs"]}</h2>{inv}</section>
<section><h2>{DT["plist"]}</h2>{plist}</section>
<section class="white"><h2>{DT["unk"]}</h2><ul><li>{DT["u1"]}</li><li>{DT["u2"]}</li><li>{DT["u3"]}</li></ul><p><a class="btn" href="../../invest/#enquiry">Send an enquiry</a></p></section>''')


# ---------- sectors
def sector(i, name, why, buyers, check, nxt):
    return f'<section class="sector" id="{i}"><h2>{name}</h2><dl><div><dt>Why here</dt><dd>{why}</dd></div><div><dt>Buyers and producers already here</dt><dd>{buyers}</dd></div><div><dt>Check first</dt><dd>{check}</dd></div><div><dt>Next step</dt><dd>{nxt}</dd></div></dl></section>'
PH = [("Jizzax_viloyati_zomin_tumani.jpg","Visola Tangirova","Zaamin nature reserve"),("Zomin_mountain-forest_state_reserve.jpg","Akobirolmasov diplomat","Zaamin mountain forest"),("Zaamin_National_Park_during_winter.jpg","Stephanieadams99","Zaamin in winter")]
gal = "".join(f'<figure><a href="https://commons.wikimedia.org/wiki/File:{urllib.parse.quote(f)}" target="_blank" rel="noopener"><img src="https://commons.wikimedia.org/wiki/Special:FilePath/{urllib.parse.quote(f)}?width=800" alt="{c}" loading="lazy" width="800" height="600"></a><figcaption>{c}. Photo: {a}, Wikimedia Commons (licence on the file page)</figcaption></figure>' for f,a,c in PH)
# ---------- import substitution
IMP = load("imports.json")["items"]
PRODUCERS = {"huaxin": "Huaxin Cement Jizzakh", "mingyuan": "Mingyuan Silk Road", "adm": "ADM group companies", "zomin": "Appliance plant in Zomin", "kcc": "KCC Paints (car paints)", "basalt": "Basalt Wool; Basalt Uzbekistan cluster", "cable": "Car wiring and optical cable makers"}
def plan(i): return f'<a href="../opportunities/{i.lower()}/">{i}</a>' if any(o["id"] == i for o in OPP["items"]) else f'<a href="../opportunities/pq35/">{i}</a>'
irows = [[f'{e(x["name"][0])}<div class="pid">HS {x["hs"]}</div>', f'{x["usd_m_2025"]:,.1f}', f'{x["usd_m_2021"]:,.1f}',
          f'{(x["usd_m_2025"]/x["usd_m_2021"]-1)*100:+.0f}%', f'{x["china_2025"]/x["usd_m_2025"]*100:.0f}%', f'{x["russia_2025"]/x["usd_m_2025"]*100:.0f}%',
          PRODUCERS.get(x["producer"], "None found"), ", ".join(map(plan, x["decree"])) or "None"] for x in sorted(IMP, key=lambda x: -x["usd_m_2025"])]
majority = sum(x["china_2025"] > x["usd_m_2025"] / 2 for x in IMP)
page("imports", "Import substitution: what Uzbekistan buys abroad", "Imports of 30 manufactured products in 2021 and 2025, with China and Russia shares and related producers and plans in Jizzakh.",
head("Import substitution", "What Uzbekistan bought abroad in 30 groups of manufactured goods, and what is already made or planned in Jizzakh. A large import is a question to study, not a proven opening.") +
f'''<section class="white"><p>China supplied more than half of the imports in {majority} of the 30 groups in 2025. Cement shows how fast a market can close: imports fell from $128 million in 2021 to $7 million in 2025, and national capacity is now well above demand. {src("imp25", "imp21", "impcn", "impru", "getm", "jinting", "goc", "bwool", "bcluster")}</p><p><a href="../feasibility/">Three feasibility briefs</a></p><p><a href="../suppliers/">Supplier directory</a></p><p><a href="../exports/">Exports from Jizzakh</a></p></section>
<section><h2>30 product groups</h2>{table(["Product", "Imports 2025, USD million", "Imports 2021, USD million", "Change", "From China", "From Russia", "Producer in Jizzakh", "Decree plans"], irows)}</section>
<section class="white"><h2>Before you use these figures</h2><ul><li>These are national imports, not demand in Jizzakh.</li><li>We have not established domestic output or willing buyers for each group. Check both before planning a plant.</li><li>Each group is a broad customs heading. A plant would make only some of the items in it.</li><li>The customs classification changed in 2022, so a few groups may not compare exactly with 2021.</li><li>"None found" means we found no producer, not that none exists. Decree plans are not proof that a plant operates.</li></ul><p><a href="../market/">Building materials market</a> · <a href="../electrical/">Electrical equipment market</a> · <a href="../car-parts/">Car parts market</a></p></section>''')

# ---------- feasibility briefs
FZ = load("feasibility.json"); C = {k: v[0] for k, v in FZ["common"].items()}
page("feasibility", C["h"], C["desc"],
head(C["h"], C["lead"]) + f'''<section class="white">{table([C["product"], C["imp"], C["view"]], [[f'<a href="{b["slug"]}/">{b["title"][0]}</a>', b["imp"], b["verdict"][0]] for b in FZ["briefs"]])}<p><a href="../imports/">Import substitution</a></p></section>''')
for b in FZ["briefs"]:
    rows = [[r[0][0], r[1][0], src(*r[2])] for r in b["rows"]]
    li = lambda k: "".join(f"<li>{x[0]}</li>" for x in b[k])
    page("feasibility/" + b["slug"], b["title"][0], C["desc"], head(b["title"][0], C["lead"]) +
    f'''<section class="white"><p><a href="../">{C["all"]}</a> <button type="button" class="printbtn" hidden>Print or save as PDF</button></p><h2>{C["view"]}</h2><p>{b["verdict"][0]}</p></section>
<section><h2>{C["know"]}</h2>{table([C["item"], C["detail"], C["source"]], rows)}</section>
<section class="white"><h2>{C["unk"]}</h2><ul>{li("unk")}</ul><h2>{C["chk"]}</h2><ul>{li("chk")}</ul><p><a class="btn" href="../../invest/#enquiry">{C["ask"]}</a></p></section>''')

# ---------- supplier directory
SUP = load("suppliers.json"); U = {k: v[0] for k, v in SUP["text"].items()}
def supl(k):
    out = ""
    for x in SUP[k]:
        cs = "".join(f'<li><a href="{e(h)}"' + (' target="_blank" rel="noopener"' if h.startswith("http") else "") + f'>{e(t)}</a></li>' for h, t in x["c"])
        note = f'<p>{x["note"][0]}</p>' if "note" in x else ""
        out += f'<li><h3>{e(x["name"])}</h3><p>{x["what"][0]}</p><ul class="contacts">{cs}</ul>{note}<p class="meta">{src(*x["src"])}</p></li>'
    return f'<ul class="suppliers">{out}</ul>'
page("suppliers", U["h"], U["lead"], head(U["h"], U["lead"]) +
f'''<section class="white"><p>{U["note"]}</p></section><section><h2>{U["own"]}</h2>{supl("own")}</section><section class="white"><h2>{U["dir"]}</h2>{supl("dir")}</section>''')

# ---------- exports
EX = load("exports.json"); X = {k: v[0] for k, v in EX["text"].items()}
pc = lambda v: f"{v / EX['total'] * 100:.1f}"
crows = [[c["name"][0], f"{c['v'] / 1000:,.1f}", pc(c["v"])] for c in EX["countries"]]
rest = EX["total"] - sum(c["v"] for c in EX["countries"])
crows.append([X["other"], f"{rest / 1000:,.1f}", pc(rest)])
grows = [[g["name"][0], f"{g['v']:,.1f}", f"{g['v'] / 182.9 * 100:.1f}"] for g in EX["goods"]]
xrows = [[f'<a href="../districts/{k}/">{dname(k)}</a>' if k != "unknown" else X["unk"], f"{v / 1000:,.1f}", pc(v)] for k, v in sorted(EX["districts"].items(), key=lambda kv: (kv[0] == "unknown", -kv[1]))]
page("exports", X["h"], X["lead"], head(X["h"], X["lead"]) +
f'''<section class="white"><dl class="kf"><div><dt>{X["total"]}</dt><dd>{X["tv"]}</dd></div><div><dt>{X["growth"]}</dt><dd>+42.4%</dd></div><div><dt>{X["imp"]}</dt><dd>{X["iv"]}</dd></div></dl><p class="meta">{src("trade9m")}</p></section>
<section><h2>{X["dh"]}</h2><p>{X["top"]}</p>{table([X["country"], X["usd"], X["share"]], crows, plot="cols")}</section>
<section class="white"><h2>{X["gh"]}</h2><p class="warn">{X["gwarn"]}</p>{table([X["group"], X["usd"], X["share"]], grows)}</section>
<section><h2>{X["rh"]}</h2><p>{X["rnote"]}</p>{table([X["district"], X["usd"], X["share"]], xrows)}</section>
<section class="white"><h2>{X["nh"]}</h2><ul><li>{X["n1"]}</li><li>{X["n2"]}</li><li>{X["n3"]}</li></ul></section>''')

page("sectors", "Priority sectors for investment in Jizzakh", "Auto and EV parts, agro-processing, electrical equipment and renewables in Jizzakh: why here, existing producers, what to check.",
head("Sectors", "Three sectors we suggest looking at first, one emerging field, and two more in brief. This is our analytical view, not an official list.") +
sector("auto","Auto and EV parts", f"Two vehicle assemblers operate in the region. Filters, seats and shock absorbers have been listed as planned local production. {src('reg')}", f"BYD (over 41,000 cars in 2026 to 20 December, {src('byd')}) and ADM Jizzakh (new hybrid and EV line, {src('adm')}).", "Actual purchase volumes, the assemblers' quality and approval requirements, and availability of trained staff. Jizzakh Polytechnic's engineering faculty trains about 300 specialists a year. " + src("infra"), 'See the <a href="../car-parts/">car parts market</a>. Ask the assemblers which parts they will buy locally, then <a href="../invest/#enquiry">ask about floor space or a plot</a>.') +
sector("agro","Agro-processing", f"7,000 ha of new orchards and vineyards are planned for 2027, along with poultry and sheep projects. {src('reg')}", f"A $140 million agro-industrial complex has been discussed with Shaanxi Orange Industrial; it is a proposal. {src('orange')}", "Water supply, raw material volumes by season, cold storage, and the limits on foreigners leasing farmland. " + src("faq"), 'Name your crop and annual volume in <a href="../invest/#enquiry">an enquiry</a>.') +
sector("energy","Electrical equipment and renewables", f"Large power projects create a local energy base and possible demand for equipment and services. {src('reg')}", f"Huadian 500 MW solar ({src('hua')}), Masdar 220 MW solar ({src('infra')}), Cengiz 550 MW gas plant ({src('cenlive')}).", "Grid connection, power purchase terms, gas infrastructure and whether operators buy equipment locally.", 'See the <a href="../electrical/">electrical equipment market</a>. Check the <a href="../costs/#industry">tax relief for electrical equipment</a>. State your power demand in MW in <a href="../invest/#enquiry">an enquiry</a>.') +
sector("waste","Waste-to-energy and circular economy", f"An emerging field: one municipal waste-to-energy project and one landfill gas grant are planned. Neither is verified as a free economic zone participant, so treat both as regional projects without assuming zone tax relief.", f"CCECC and Cevia Enviro: $130 million, 1,000 tonnes a day and a stated 110 million kWh of electricity, with power purchase and waste supply guaranteed for 30 years ({src('wte')}). K-eco: $6.2 million grant to reclaim a landfill, capture its gas and generate power ({src('keco')}).", f"Feedstock volume and quality, environmental approvals, and the status of both projects. Official plans also seek investors for sorted waste collection and processing in Sharaf Rashidov district. {src('pq35')}", 'Possible openings, in our view: sorting and recycling, industrial waste management and environmental equipment. No project terms are published for these; say which interests you in <a href="../invest/#enquiry">an enquiry</a>.') +
f'''<section class="white"><h2>Also here, in brief</h2><div class="sec"><h3>Building materials and glass</h3><p>Huaxin Cement and Mingyuan Silk Road already produce here. A nuclear power plant under construction in Forish district is expected to need about $2.2 billion of construction materials, and a 200 ha supplier zone is planned. {src("egi")} <a href="../land/#egizbulak">About the planned zone</a></p><p>Check market overcapacity, energy cost and environmental rules. <a href="../market/">Building materials market</a></p></div>
<div class="sec"><h3 id="tourism">Zomin tourism</h3><p>Resorts in Zomin, Bakhmal and Forish are to be linked into one route. {src("reg")}</p><p>Check seasonality, roads, water and nature protection rules.</p></div><div class="gal">{gal}</div></section>''')

page("market", "Building materials market: demand, imports and supply in Uzbekistan", "Which building materials Uzbekistan imports, where capacity already exceeds demand, and who could buy from a plant in Jizzakh.",
head("Building materials market", "Import demand is in finished products such as paints, sealants and wallpaper. Cement and ordinary tiles are already oversupplied.") +
f'''<section class="white" id="imports"><h2>What is imported</h2><p>Uzbekistan imported $791 million of building materials in 2024 and exported $333 million. China supplied 36% of the imports, Russia 19% and Türkiye 12%. {src('getm')}</p>
{table(["Product","Imports in 2024, USD million","Exports in 2024, USD million"],[
["Plastic plates and sheeting","86","Outside top ten"],
["Paints and varnishes","78","Outside top ten"],
["Sealants and putty","66","Outside top ten"],
["Wallpaper","64","9"],
["Plastic pipes and fittings","60","16"],
["Cellular plastics","58","26"],
["Ceramic tiles","52","58"],
["Worked building stone","45","21"]], plot="cols")}
<p class="meta">These are eight of the ten largest import groups; the names of the other two are cut off in the source. There is no official list of building materials, so totals differ between sources: the industry association reports higher exports.</p></section>
<section id="products"><h2>Where a new plant could fit</h2><p class="meta">The last column is our reading of the figures, not advice from the sources.</p>
{table(["Product","Demand","Supply already here","Our reading","Source"],[
["Paints, sealants and construction chemicals","$144 million imported in 2024","A $30 million paint plant with Betek of Türkiye is being built near Tashkent","Worth studying. Know-how and brand matter more than capacity.",src('getm','matm')],
["Plastic sheets, pipes and foams","$204 million imported in 2024","Pipes and foams are also exported; 174,500 tonnes of PVC pipes and fittings made in 2024","Look for the grades that are imported, not the whole group.",src('getm')],
["Ceramic tiles","$52 million imported in 2024; large-format tiles are $25 million a year","Capacity is three times domestic demand","Avoid ordinary tiles. Only large-format has visible import demand.",src('getm','matm')],
["Construction glass","57.7 million m² needed in 2024, 13% of it imported","Three plants can make 59 million m² a year, one of them Mingyuan in Jizzakh","Plain glass is covered. Energy-efficient glass is named among the imports.",src('glassm','matm')],
["Basalt and mineral wool","Exports of $31 million in 2024","Several plants operate. Two basalt plants in Forish were put up for auction in 2026","Find out why those plants were put up for sale before building another.",src('getm','bas')],
["Cement","18.1 million tonnes needed in 2024","About 40 million tonnes of capacity in 42 plants. Prices fell from $65–70 to $42–47 a tonne","Avoid, unless the plant has a signed buyer.",src('getm')]])}</section>
<section class="white" id="buyers"><h2>Who could buy</h2><ul>
<li><strong>The nuclear power plant in Forish.</strong> It is expected to need $2.2 billion of building materials. At least 30% of its goods are to be local, up from an estimated 21%. {src('matm','nppm')}</li>
<li><strong>Works around the plant.</strong> Plans include 388 km of power lines, 141 km of water pipelines, 39.5 km of roads, 11 km of railway and a town of about 10,000 flats. Local goods and services are to make up 60 to 70%. {src('nppm')}</li>
<li><strong>State-funded construction.</strong> From 2027 it must give priority to local products. A separate section of the state procurement portal is planned, for a market of 15 to 20 trillion soum a year. {src('matm')}</li>
<li><strong>Neighbouring countries.</strong> Kazakhstan, Russia, Kyrgyzstan and Tajikistan take nearly 90% of exports. {src('getm')}</li></ul>
<p><a href="../land/#egizbulak">About the planned zone</a></p></section>
<section id="risks"><h2>Risks to check</h2><ul>
<li>Kazakhstan banned imports of cement and some other building materials for six months from 31 May 2026. We have not confirmed whether the ban was extended. {src('kzban')}</li>
<li>Buyers often prefer products with international certificates, because local certification is not trusted. {src('getm')}</li>
<li>Energy supply in winter is unreliable for heavy producers such as cement and brick plants. {src('getm')}</li>
<li>The nuclear plant is being built by Russia's Rosatom. Check sanctions and payment rules in your country before you plan to supply it.</li></ul></section>
<section class="white" id="gaps"><h2>What we could not find</h2><ul>
<li>Demand or imports for Jizzakh region on its own.</li>
<li>A public list of the 70 products wanted for the nuclear plant, with quantities and standards.</li>
<li>How a supplier qualifies, and whom to contact.</li>
<li>Selling prices by product, except for cement.</li></ul>
<p><a href="../invest/#enquiry">Write an enquiry</a></p></section>''')

page("car-parts", "Car parts market: demand, imports and supply in Uzbekistan", "Which car parts Uzbekistan imports, which are already made in Jizzakh, and what to ask BYD and ADM before planning a plant.",
head("Car parts market", "Imports are largest in gearboxes, body parts, brakes and steering. Plastic trim, seats and body panels already have makers in Jizzakh.") +
f'''<section class="white" id="imports"><h2>What is imported</h2><p>Uzbekistan imported $1.54 billion of car parts in 2025, up from $1.26 billion in 2024. China supplied 37% and South Korea 30%. {src('c8708','c8708y','c8708p')}</p>
<p><a href="../../assets/car-parts-brief.pdf">Download the two-page brief (PDF, in English)</a></p>
{table(["Product","Imports in 2025, USD million"],[
["Gearboxes and parts","439.9"],
["Other parts and accessories","242.8"],
["Body parts, except bumpers, glass and seat belts","191.9"],
["Brakes and parts","139.8"],
["Steering systems","118.1"],
["Wheels and parts","107.5"],
["Drive axles","106.9"],
["Suspension","70.3"]], plot="cols")}
<p class="meta">Customs group 8708, the eight largest product groups. Engines, tyres, batteries, glass and seats are counted in other groups. The other product groups make up the remaining $124 million. Imports of all seats, not only car seats, were $110 million in 2025, including $14.7 million of motor vehicle seats. {src('c9401')}</p></section>
<section id="local"><h2>Already made in the Jizzakh zone</h2><p>These six companies belong to or work with the ADM group. Their plants were designed mainly around ADM's own models. {src('admgrp')}</p>
{table(["Company","Product","Stated capacity"],[
["ADM Stamping","Body panels","120,000 sets a year"],
["ADM Component","Body frame parts, door frames, cross members","50,000 vehicle kits a year in the first stage; 150,000 planned"],
["ADMC Dasan","Bumpers, door trims, consoles","Parts for over 40,000 vehicles a year"],
["Youngsan","Front and rear seats","Not stated"],
["DMC Jizzakh","Rubber seals for doors, windows and boots","Not stated"],
["KCC Paints","Car paints, mixing and colour matching","Not stated"]])}</section>
<section class="white" id="products"><h2>Where a new plant could fit</h2><p class="meta">The last column is our reading of the figures, not advice from the sources.</p>
{table(["Product","Demand","Supply already here","Our reading","Source"],[
["Gearboxes, steering and drive axles","$665 million imported in 2025","ADM imports its gearboxes. We found no maker in Jizzakh","The largest gap and the hardest to enter. Realistic for a company that already supplies a carmaker.",src('c8708','autos')],
["Brakes, shock absorbers and suspension","$210 million of brakes and suspension imported in 2025","ADM imports shock absorbers and suspension parts. Shock absorbers are on the list of planned local production","Worth studying first. These parts wear out, so repair shops could buy them as well as carmakers.",src('c8708','autos','reg')],
["Lithium-ion batteries","$423 million imported in 2025, for all uses","We found no maker in Jizzakh","Do not read this as car demand. China supplied almost all of it. The figure also covers other uses, such as power storage.",src('c8507')],
["Body panels","$192 million of body parts imported in 2025","ADM Stamping can press 120,000 sets a year. ADM made 41,764 cars in ten months of 2026","Avoid, unless another carmaker orders from you.",src('c8708','admgrp','car10')],
["Plastic trim, seats and rubber seals","Needed by both carmakers; no volumes published","Three makers already supply these parts in the Jizzakh zone","Crowded if you sell only to ADM. Ask BYD which of these it still imports.",src('admgrp')]])}</section>
<section id="buyers"><h2>Who could buy</h2>
{table(["Carmaker","Cars made, January to October 2026","Share of output"],[
["UzAuto Motors","325,782","79.3%"],
["ADM Jizzakh","41,764","10.2%"],
["BYD Uzbekistan Factory","31,541","7.7%"],
["Asaka Motors","11,774","2.9%"]])}<p class="meta">{src("car10")}</p><ul>
<li><strong>BYD, Jizzakh.</strong> Works with 12 local companies that make nearly 200 types of parts. Another 100 types are being localised for the Yuan Up. Local content is to reach at least 40%, and output 60,000 cars in 2027. {src('byduza')}</li>
<li><strong>ADM, Jizzakh.</strong> Makes Kia, Chery and Haval cars. It reported local content above 40% after its press shop opened in September 2026. Engines, gearboxes, shock absorbers and suspension parts were still imported in March 2026. {src('anh','autos')}</li>
<li><strong>UzAuto Motors, outside Jizzakh.</strong> By far the largest carmaker. A plant that supplies only the two Jizzakh factories would serve about 18% of national output. {src('car10')}</li></ul></section>
<section class="white" id="rules"><h2>Rules that affect parts makers</h2><ul>
<li>Makers of electric and hybrid cars pay no customs duty on listed imported parts until 1 January 2030. Your price will be compared with duty-free imports. {src('evlaw')}</li>
<li>The same carmakers must source glass, seats, plastic parts, door trim, dashboards and bumpers with local companies within 36 months of starting a project. If they miss the production requirements, they have to repay the relief. {src('evlaw')}</li>
<li>A bill passed in December 2026 proposed a 1% duty in place of full customs exemptions granted by presidential decree. Reports on the signed law do not mention this change, so check with customs before you count on a zero rate. {src('gaz27','tlaw')}</li></ul></section>
<section id="risks"><h2>Risks to check</h2><ul>
<li>Jizzakh factories run below capacity. ADM can build 100,000 cars a year but made 41,764 in ten months of 2026. Plans are not orders. {src('admj','car10')}</li>
<li>Reports about BYD's suppliers differ: about 20 companies in October 2026, 12 in December. Ask for the current list. {src('bydloc','byduza')}</li>
<li>Carmakers approve each supplier and each part. Ask about tests, quality certificates and how long approval takes before you order equipment.</li></ul></section>
<section class="white" id="gaps"><h2>What we could not find</h2><ul>
<li>The list of parts that BYD and ADM want to buy locally, with volumes.</li>
<li>Purchasing contacts and minimum order sizes at either factory.</li>
<li>The customs duty on each part, confirmed in the official tariff. Check it by customs code.</li></ul>
<p><a href="../invest/#enquiry">Write an enquiry</a></p></section>''')

page("electrical", "Electrical equipment market: demand, imports and supply in Uzbekistan", "What electrical equipment Uzbekistan imports, which products must be bought locally, and where a new plant in Jizzakh could fit.",
head("Electrical equipment market", "Control panels, cable and power converters lead imports. Publicly funded projects must buy part of their equipment from local makers.") +
f'''<section class="white" id="imports"><h2>What is imported</h2>
{table(["Product","Imports in 2025, USD million"],[
["Control panels and switchboards","290.1"],
["Cable and wire","263.0"],
["Power converters, including inverters and chargers","186.3"],
["Transformers","176.2"],
["Refrigerators and freezers","173.6"],
["Switches, sockets and circuit breakers","117.3"],
["Washing machines","79.5"]], plot="cols")}
<p class="meta">Transformers are our sum of seven customs groups. {src('c8537','c8544','c8504','c8418','c8536','c8450')}</p>
<p>China supplied 86% of transformers and converters, 49% of cable and 37% of control panels. Uzbekistan also exported $51 million of cable and wire, 58% of it to Turkey. {src('c8504','c8544','c8537')}</p></section>
<section id="local"><h2>Already in Jizzakh region</h2><ul>
<li>Large companies in the region made 1.3 trillion soum of electrical equipment in January to October 2026, about 5% of the national total. {src('eljz')}</li>
<li>A household appliance plant in Zomin has started work, with a stated capacity of 4 million units a year. We found no figure for its actual output. {src('reg')}</li>
<li>A second plant, for 300,000 Midea appliances a year, was close to completion in July 2025. We could not confirm that it has opened. {src('midea')}</li></ul></section>
<section class="white" id="products"><h2>Where a new plant could fit</h2><p class="meta">The last column is our reading of the figures, not advice from the sources.</p>
{table(["Product","Demand","Supply already here","Our reading","Source"],[
["Inverters, EV chargers and other converters","$186 million imported in 2025. This also includes ordinary power supplies","Named as an opportunity for Jizzakh in November 2026. We found no investor or maker","Worth studying first. Ask for import data on inverters and chargers alone.",src('c8504','evch')],
["Control panels and switchboards","$290 million imported in 2025, up 41% in a year. Low-voltage panels were $222 million","NURA Electric opened a $50 million complex in Tashkent region in September 2026. We found no maker in Jizzakh","The largest and fastest-growing group. Check first which panels local makers cannot supply.",src('c8537','volt')],
["Cable and wire","$263 million imported in 2025. Public projects must use at least 70% local cable","41 cable projects worth $2.5 billion are planned nationwide. In Jizzakh we found makers of car wiring and optical cable, but none of power cable","Demand is protected, but many rivals are coming. Secure copper and buyers first.",src('c8544','pp304','el164')],
["Transformers","$176 million imported in 2025. The 70% local rule also applies","The Chirchiq plant made 4,400 MVA in 2025. A new plant for 5,000 MVA a year was agreed in November 2026","Hard to enter without a grid company as a buyer.",src('c8504','chtz','volt')],
["Electric motors and generators","$155 million to $163 million imported in 2025; our source gives both totals. Public projects must use at least 50% local motors and pumps","We could not confirm what local makers produce now","Possible, but map the local makers before going further.",src('c8501','pp304')],
["Refrigerators and washing machines","$253 million imported in 2025","A Zomin plant with a stated capacity of 4 million appliances a year has started work","Avoid finished appliances. Ask that plant which parts it buys.",src('c8418','c8450','reg')]])}</section>
<section id="buyers"><h2>Who could buy</h2><ul>
<li><strong>Public buyers.</strong> They spend about 10 trillion soum a year on electrical products, roughly $830 million. {src('elnov')}</li>
<li><strong>Energy projects built with private partners.</strong> At least 25% of products must be local, including 70% of cable. {src('elnov')}</li>
<li><strong>The nuclear plant in Forish.</strong> <a href="../land/#egizbulak">See the planned supplier zone</a></li></ul></section>
<section class="white" id="rules"><h2>Rules that help local makers</h2><ul>
<li>Since 1 January 2026, publicly funded projects must use at least 30% local electrical goods overall, 70% for cable and transformers, and 50% for pumps and motors. {src('pp304')}</li>
<li>A decree of 23 December 2026 on product standards amended this document. We have not seen which points changed, so check the current text.</li>
<li><a href="../costs/#industry">Tax relief for electrical equipment makers</a></li></ul></section>
<section id="risks"><h2>Risks to check</h2><ul>
<li>Competition will grow. The government plans 164 projects worth $11.6 billion in this industry and related sectors over three years. {src('el164')}</li>
<li>Being local is not enough. Ask each buyer which certificates, tests and past deliveries it requires.</li>
<li>Import figures come from a copy of UN trade data, not from Uzbek customs. Ask customs for data by exact code before you size a plant.</li></ul></section>
<section class="white" id="gaps"><h2>What we could not find</h2><ul>
<li>Who may buy copper from the Almalyk plant today, and on what terms. The old regulation was repealed in 2022. {src("cureg")}</li>
<li>Yearly purchases of the grid companies by product.</li>
<li>Reliable import figures for solar panels. Our source gives two very different totals.</li>
<li>Import duties confirmed in the official tariff.</li>
<li>Whether several electrical plants opened in the Jizzakh zone between 2015 and 2023 still operate.</li></ul>
<p><a href="../invest/#enquiry">Write an enquiry</a></p></section>''')

# ---------- costs
page("costs", "Costs, taxes and incentives for investors in Jizzakh", "Wages, energy tariffs, 2027 tax rates, free economic zone relief, tax relief for direct foreign investment and investor guarantees.",
head("Costs and incentives", "Check which rule applies to your company and on what date. Uzbekistan changed zone tax relief in 2026.") +
f'''<section class="white"><h2>Wages, energy and distance</h2>{table(["Item","Value","In US dollars","Source"],[
["Average monthly wage, Jizzakh","5.51 million soum","≈$456",src("wage")],["Minimum monthly wage","1.36 million soum","≈$113",src("minw")],
["Business electricity, base tariff, per kWh","1,100 soum","≈$0.09",src("tar")],["Large industrial users, semi-peak hours, per kWh","about 733 soum","≈$0.06",src("tou")],
["Business natural gas, per m³","2,000 soum","≈$0.17",src("tar")],["Jizzakh city to Tashkent","180 km","",src("loc")],["Jizzakh city to Samarkand","90 km","",src("loc")]])}
<p class="meta">Converted at 12,084 soum per dollar. {src("fx")}. Under the September 2026 time-of-use change, night hours are charged at the standard rate; the source does not state the start date.</p></section>
<section id="taxes"><h2>Main tax rates in 2027</h2>{table(["Tax","Rate","Source"],[["Corporate income tax","15%",src("tax27")],["VAT","12%",src("tax27")],["Personal income tax","12%",src("tax27")],["Social tax (non-budget employers)","12%",src("soc27")],["Property tax for companies","1.5%",src("gaz27")],["Turnover tax for small firms","4%",src("gaz27")]])}<ul><li>The president signed the 2027 tax changes on 29 December 2026 (Law ZRU-1216). We read reports on the signed law, not its full text. {src('tlaw')}</li><li>Land tax and other rates set as fixed amounts rise by about 6%. {src('tax27','gaz27')}</li><li>Companies with income above 12,000 base units a year, about 5.28 billion soum, pay VAT and profit tax instead of turnover tax. {src('tlaw')}</li></ul></section>
<section class="white" id="incentives"><h2>Free economic zone participants</h2><p>Three separate rules with different bands. Do not mix them.</p>
<h3>Land and property tax exemption</h3>{table(["Investment","Years"],[["$300,000 to $3 million","3"],["$3 to 5 million","5"],["$5 to 10 million","7"],["Over $10 million","10"]])}<p class="meta">{src("faq","gide")}</p>
<h3>Profit tax: depends on when you got participant status</h3>{table(["Investment","Status before 1 April 2026: profit tax exemption","Status from 1 April 2026: accelerated depreciation instead"],[["$3 to 5 million","3 years","for 3 years"],["$5 to 15 million","5 years","for 5 years"],["$15 million or more","10 years","for 10 years"]])}<p class="meta">{src("bux","pwc")}</p>
<h3>Customs and VAT</h3><ul><li>No customs duty on approved equipment not produced in Uzbekistan; the clearance fee still applies.</li><li>Relief also covers certain construction materials, and inputs for export goods.</li><li>VAT on imports can be deferred for up to 120 days.</li></ul><p class="meta">{src("pwc","gide")}</p>
<p class="warn">A bill passed in December 2026 proposed a 1% duty in place of full customs exemptions granted by presidential decree. Reports on the signed law do not mention this change, so check with customs before you count on a zero rate. {src('gaz27','tlaw')}</p>
<p class="warn">A 200 ha special zone announced for Egizbulak, Forish district, is to have its own tax and customs terms. They had not been published when we checked on 1 January 2027, so none of the tables above can be assumed to apply. <a href="../land/#egizbulak">About the planned zone</a></p>
<p class="warn">Water-use tax: no new relief from 1 January 2026. Participants already using it keep it until it expires. {src("orq1108")}</p></section>
<section id="fdi"><h2>Direct private foreign investment outside the zones</h2><p>Tax Code article 471 gives exemption from land and property taxes in approved sectors. Water-use tax was removed from this relief on 1 January 2026; companies already using it keep it until it expires.</p>{table(["Investment","Years"],[["$300,000 to $3 million","3"],["$3 to 10 million","5"],["Over $10 million","7"]])}
<p>Main conditions: outside Tashkent city and region (Jizzakh qualifies); no guarantee from the Republic of Uzbekistan for the investment; foreign share of at least 33%, or 15% in a joint-stock company; freely convertible currency or new modern equipment; at least half of the saved money reinvested.</p><p>If the company stops operating within a year after the relief ends, it must repay the relief before taking profit or capital out of the country (article 472).</p><p class="meta">{src("gide","orq1108")}. Band edges are as the guide states them; confirm which band applies to an exact threshold amount.</p></section>
<section class="white" id="industry"><h2>Relief for particular industries</h2><p>These apply across Uzbekistan, not only in Jizzakh, and most were adopted or extended in late 2026. Ask a tax adviser whether they can be combined with zone relief.</p>
{table(["Who","Relief","Period","Source"],[
["Makers of electrical equipment, if it brings in at least 80% of sales","Profit tax and property tax rates cut by half","To 1 January 2030",src('norma')],
["Local suppliers of materials and parts to them, if this is at least half of revenue","Property tax rate cut by half. Needs registration on cooperation.uz and a state share below 50%","1 January 2027 to 1 January 2030",src('pp325','norma')],
["Forbes Global 2000 companies investing at least $50 million in electrical equipment, electronics or robotics","No profit, property or land tax. The agreement sets a value-added target above 40% within three years and at least 3% of profit for research","10 years",src('pp325','tlaw')],
["Real estate projects of at least $50 million, excluding housing","No property or land tax. Foreign share of at least 50% and a term of at least 20 years","End of the project term",src('ey1205')],
["Transport and logistics centres","No property or land tax","To 1 January 2040",src('tlaw')],
["Greenhouses, if they bring in at least 60% of income","No turnover tax","2027 to 2029",src('gaz27')]])}
<h3>Other support for electrical equipment</h3><ul>
<li>New projects can write off buildings and equipment over three years.</li>
<li>The state covers part of the interest on investment loans issued in 2026 to 2028, on up to 20 billion soum of the loan.</li>
<li>Ready buildings with utilities are to be offered in special economic zones. No Jizzakh site is named.</li></ul><p class="meta">{src("pp325")}</p></section>
<section id="guarantees"><h2>Investor guarantees</h2>{table(["Guarantee","What the law says","Article"],[["Moving money","Free transfer after taxes; it can be suspended in listed cases such as insolvency or a court ruling","17"],["Stability","For 10 years, later changes that worsen listed conditions do not apply; national-security exceptions","19"],["Expropriation","No nationalisation; expropriation only in emergencies, with compensation","21"]])}<p class="meta">{src("zru")}</p></section>''')

# ---------- calculators
def num(n, label, value="", step="any", lo=0, hi=None, req=False):
    return f'<label>{label}<input name="{n}" type="number" min="{lo}"{"" if hi is None else f" max=\"{hi}\""} step="{step}" value="{value}" inputmode="decimal"{" required" if req else ""}></label>'
def neg(n, label, value): return f'<label>{label}<input name="{n}" type="number" min="-100" max="1000" step="any" value="{value}" required></label>'
def choose(n, label, opts): return f'<label>{label}<select name="{n}">' + "".join(f'<option value="{k}">{v}</option>' for k,v in opts) + '</select></label>'
def tool(i, title, intro, fields, note):
    return (f'<section class="calc{" white" if i in ("opc","tax") else ""}" id="{i}"><h2>{title}</h2><p>{intro}</p><div class="calcols"><form id="f-{i}" autocomplete="off">{fields}'
            f'<div class="actions"><button type="reset">Reset</button></div></form><div><div class="out" id="o-{i}" aria-live="polite"></div></div></div>{note}</section>')
grp = lambda t, *f: f'<fieldset><legend>{t}</legend>{"".join(f)}</fieldset>'
W = REG["regions"]["jizzakh"]["wage_2026_9m"]
opc = (grp("Staff and monthly gross wages, soum", num("n1","Production employees",100), num("w1","Wage, production",W,req=True), num("n2","Engineers"), num("w2","Wage, engineer",W,req=True), num("n3","Administrative staff"), num("w3","Wage, administrative",W,req=True), num("soc","Employer social tax, %",12,hi=100,req=True)) +
 grp("Utilities per month", num("el","Electricity, kWh"), num("elp","Electricity price, soum per kWh",1100,req=True), num("gas","Gas, cubic metres"), num("gasp","Gas price, soum per cubic metre",2000,req=True), num("wat","Water, cubic metres"), num("watp","Water price, soum per cubic metre")) +
 grp("Other costs per month, soum", num("rent","Property rent"), num("log","Logistics"), num("mnt","Maintenance"), num("oth","Other")) +
 grp("Conversion", num("fx","Soum per US dollar",12084,lo=1,req=True), num("units","Units produced per month")))
reg = [("jizzakh","Jizzakh"),("syrdarya","Syrdarya"),("samarkand","Samarkand"),("navoi","Navoi"),("uzbekistan","Uzbekistan")]
RW = {"jizzakh": REG["regions"]["jizzakh"]["wage"][-1]}
for k,_ in reg[1:]: RW[k] = REG["regions"][k]["wage"]
W26 = {k: REG["regions"][k]["wage_2026_9m"] for k,_ in reg}
cmpf = choose("period","Wage period",[("w26","January to September 2026"),("w25","Full year 2025")]) + grp("Average monthly wage, soum", *[num("r_"+k, v, W26[k], req=True).replace("<input ", f'<input data-w26="{W26[k]}" data-w25="{round(RW[k])}" ') for k,v in reg])
taxf = (choose("route","Route",[("zone","Free economic zone participant"),("fdi","Direct foreign investment outside the zones")]) + num("amt","Investment, US dollars") +
 choose("date","Zone participant status obtained",[("new","From 1 April 2026"),("old","Before 1 April 2026")]) + num("share","Foreign share, %",hi=100,req=True) +
 choose("jsc","Joint-stock company",[("no","No"),("yes","Yes")]) + choose("sector","Sector approved for this relief",[("unknown","Not checked"),("yes","Yes"),("no","No")]) +
 choose("guar","Investment made without a guarantee from the state",[("unknown","Not checked"),("yes","Yes"),("no","No")]) + choose("cur","Invested in convertible currency or new equipment",[("yes","Yes"),("no","No")]) + choose("reinv","At least half of the saved tax reinvested",[("yes","Yes"),("no","No")]))
fin = (grp("Your assumptions, US dollars", num("capex","Initial capital spending"), num("wc","Working capital"), num("rev","Revenue in year 1"), num("cost","Operating costs in year 1"), num("res","Residual value at the end",0)) +
 grp("Rates and duration", num("years","Project duration, years",10,"1",1,40,True), neg("gr","Revenue growth a year, %",0), neg("gc","Cost growth a year, %",0), num("disc","Discount rate, %",15,hi=100,req=True), num("tax","Corporate income tax, %",15,hi=100,req=True), num("hol","Years without profit tax",0,"1",0,40)) +
 grp("Scenario changes", neg("c_rev","Conservative: change in revenue, %",-15), neg("c_cost","Conservative: change in costs, %",10), neg("o_rev","Optimistic: change in revenue, %",10), neg("o_cost","Optimistic: change in costs, %",-5)))
K = {"month":"Per month","year":"Per year","soum":"Soum","usd":"US dollars","total":"Total operating cost","labour":"Labour","l1":"Production staff","l2":"Engineers","l3":"Administrative staff","social":"Social tax","util":"Utilities","elec":"Electricity","gasx":"Gas","water":"Water","other":"Other costs","unit":"Cost per unit","nowater":"Water use is entered but its price is not, so water is not counted.",
"region":"Region","cmp":"Monthly cost, US dollars","diff":"Against Jizzakh","needstaff":"Enter staff numbers or costs above to compare.",
"lp":"Land and property tax exemption","pt":"Profit tax exemption","ad":"Accelerated depreciation, not a tax exemption","yrs":"{n} years","none":"No relief at this amount","enter":"Enter the investment amount.","edge":"The amount is exactly on a band edge. Confirm which band applies.","if":"Preliminary result, not a confirmed entitlement. Relief applies only if you meet every condition and the authorities confirm it.","zone":"You need participant status in a free economic zone.","fail":"With these answers the conditions are not met.","f_share":"The foreign share is below the minimum.","f_sector":"The sector is not approved for this relief.","f_cur":"The investment form does not qualify.","f_reinv":"The reinvestment condition is not met.","f_guar":"The investment has a state guarantee, so this relief does not apply.","u_guar":"Check that the investment carries no guarantee from the state.","bad":"Correct the marked fields to see a result.","r_range":"{f}: enter a number from {a} to {b}.","r_min":"{f}: enter a number of {a} or more.","r_whole":"{f}: enter a whole number from {a} to {b}.","mism":"The Jizzakh figure here differs from the total above because the two use different wages.","u_sector":"Check that your sector is on the approved list.",
"base":"Base case","cons":"Conservative","opt":"Optimistic","measure":"Result","npv":"Net present value","irr":"Internal rate of return","pb":"Payback, years","dpb":"Discounted payback, years","be":"Revenue change for zero net present value","never":"Not within the project","noirr":"No solution","multi":"More than one solution; rely on net present value.","flows":"Annual cash flow, base case","yr":"Year","cf":"Cash flow","cum":"Cumulative","need":"Enter capital spending, revenue and costs to see results.","reslim":"Residual value cannot exceed capital spending.","yrlim":"Duration must be between 1 and 40 years.","ind":"Indicative only. Check every assumption before a decision.","print":"Print the results"}
keys = '<ul id="ck" hidden>' + "".join(f'<li data-k="{k}">{v}</li>' for k,v in K.items()) + '</ul>'
body = (head("Calculators", "Estimate costs, tax relief and returns with your own assumptions. What you type stays in your browser.") +
 '<noscript><p class="warn">The calculators need JavaScript.</p></noscript><section class="jump"><p><a href="#opc">Operating costs</a> · <a href="#loc">Compare regions</a> · <a href="#tax">Tax relief</a> · <a href="#fin">Project returns</a></p><p><button type="button" class="printbtn" hidden>Print the results</button></p></section>' +
 tool("opc","Operating costs","The wage and price boxes start with published figures and an example of 100 production employees. Replace them with your own.", opc,
  f'''<p class="meta">The starting wage is the regional average for January to September 2026, not a rate for a particular job. {src("wage")}. Social tax: {src("soc27")}. Electricity and gas are base business tariffs: {src("tar")}. Exchange rate: {src("fx")}. No water price is filled in because we have no verified one.</p>''') +
 tool("loc","Compare regions","Uses your staff, utility and other costs from above. Only the wage differs: every employee is paid the average wage of that region in the period you choose.", cmpf,
  f'''<p class="meta">Wages for 2026: {src("wage")}; for 2025: {src("swage")}. The 2026 figures leave out small businesses and farms and may not cover the same employers as 2025, so do not read the difference as wage growth. The same utility prices and other costs are used for every region. Check local rents and connection costs yourself.</p>''') +
 tool("tax","Tax relief check","Shows the published relief band for your answers. It does not grant or calculate relief.", taxf,
  f'''<p class="meta">Zone rules: {src("faq","gide")}, profit tax: {src("bux","pwc")}. Outside zones (Tax Code article 471): {src("gide","orq1108")}. Water-use tax gets no new relief from 1 January 2026. Foreign share, state guarantee, currency, sector and reinvestment answers apply only to the route outside zones.</p>''') +
 tool("fin","Project returns","Enter your own figures. Nothing about revenue or costs is filled in for you.", fin,
  '''<details class="method"><summary>How this is calculated</summary><ul><li>Year 0 cash flow is minus capital spending and working capital.</li><li>Yearly cash flow is revenue minus operating costs minus profit tax.</li><li>Capital spending less residual value is depreciated in equal parts over the project. Tax applies to profit after depreciation. Losses are not carried forward.</li><li>Working capital and residual value return in the last year.</li><li>Payback is the point after which the cumulative cash flow stays at zero or above.</li><li>Accelerated depreciation, loan finance, inflation adjustments, VAT and dividends are not modelled.</li></ul></details>''') + keys)
page("calculators", "Investment calculators for Jizzakh: costs, tax relief and returns", "Operating cost, regional comparison, tax relief and project return calculators for investors in Jizzakh. Figures stay in your browser.", body)
out = R/"en"/"calculators"/"index.html"
out.write_text(out.read_text(encoding="utf-8").replace('</body>', f'<script src="../../assets/calc.js?v={ver("calc.js")}"></script></body>'), encoding="utf-8")

# ---------- invest
F = lambda n,l,t="text",req=False,full=False: f'<label class="{"full" if full else ""}">{l}{" (required)" if req else ""}' + (f'<textarea name="{n}" rows="4"{" required" if req else ""}></textarea>' if t=="area" else f'<input name="{n}" type="{t}"{" required" if req else ""}{" min=\"0\" step=\"any\"" if t=="number" else ""}>') + '<span class="err" aria-live="polite"></span></label>'
sel = lambda n,l,o,req=False: f'<label>{l}{" (required)" if req else ""}<select name="{n}"{" required" if req else ""}><option value="">Choose</option>' + "".join(f"<option>{x}</option>" for x in o) + '</select><span class="err" aria-live="polite"></span></label>'
proj = '<label class="full">Project<select name="project"><option value="">No particular project</option>' + "".join(f'<option value="{o["id"]}">{o["id"]} · {e(o["title"][0])}</option>' for o in OPP["items"]) + '</select><span class="err" aria-live="polite"></span></label>'
form = (proj+F("name","Name",req=True)+F("company","Company",req=True)+F("country","Country",req=True)+F("email","Email","email",True)+
 sel("sector","Sector",["Auto and EV parts","Agro-processing","Electrical equipment and renewables","Building materials and glass","Waste and recycling","Tourism","Other"],True)+
 sel("range","Investment range (USD)",["Under 300,000","300,000 to 3 million","3 to 10 million","10 to 15 million","15 million or more","Not decided"])+
 F("land","Land needed (ha)","number")+F("power","Power needed (MW)","number")+F("timing","Timing")+F("message","Message","area",True,True))
page("invest", "How to invest in Jizzakh: steps, documents and contacts", "Steps to register a company and join a zone in Jizzakh, documents, visas, contacts and an enquiry form.",
head("How to invest", "Settle the site and the tax regime before you commit money.") +
f'''<section class="split"><div><h2>Steps</h2><ol class="steps">
<li>Choose a sector and a site. <a href="../land/">Compare zones</a>.</li>
<li>Get a personal ID number (PINFL). It is free for foreigners, usually 2 to 4 working days.</li>
<li>Reserve a name, register the company (online at Birdarcha or at a Public Services Centre) and register for tax. Online LLC registration usually takes 1 to 3 days.</li>
<li>Open a bank account and get a licence if your activity needs one.</li>
<li>For a zone plot, apply to the directorate with a feasibility study, then auction, agreements and certificate. <a href="../land/">Details</a>.</li></ol><p class="meta">{src("faq","brochure")}</p></div>
<div><h2>Documents</h2><ul><li>Passport of the founder or representative, with power of attorney if needed.</li><li>Company registration documents; the registration service lists them by company type.</li><li>Feasibility study or business plan for a zone application.</li><li>Full zone application list: <strong>not published here, ask the directorate</strong>.</li></ul>
<p>For help from the investment promotion agency, its FAQ asks for an English business plan, presentations in Uzbek and English, project cost above $1 million and more than half of the initial cost from the owner's funds. {src("faq")}</p>
<h2>Visas</h2><p>Many nationalities can enter without a visa, usually for 30 days; others can use e-visa.gov.uz. Foreigners must register their place of stay within 3 working days. Check current rules before travel. {src("faq")}</p>
<h2 id="contacts">Contacts</h2><p><strong>Jizzakh free economic zone directorate</strong><br><a href="tel:+998722215303">{PHONE}</a><br>{CONTACT}<br><a href="https://fezjizzakh.uz/" target="_blank" rel="noopener">fezjizzakh.uz</a></p>
<p><strong>Investment promotion agency</strong><br><a href="tel:+998712020210">+998 71 202 02 10</a> {src("agency")}</p></div></section>
<section class="white" id="enquiry"><h2>Send an enquiry</h2><p>The form opens a prefilled message in your email app, addressed to {CONTACT}. Nothing is stored on this site, and we cannot guarantee a reply.</p>
<noscript><p><a class="btn" href="{MAIL}">Open email template</a></p></noscript>
<form id="enq" class="enq" data-to="{CONTACT}" novalidate hidden>{form}<div class="full actions"><button class="btn" type="submit">Open in email</button><button type="button" id="copy">Copy text</button><span id="status" role="status"></span></div></form></section>''')
# ---------- sources
srows = [[f'<a href="{e(v[0])}" target="_blank" rel="noopener">{e(v[1])}</a>', e(v[2]), e(v[3])] for v in S.values()]
page("sources", "About and sources: Invest in Jizzakh", "All sources used on this site, when they were checked, and where they disagree.",
head("About and sources", "Each figure is marked as actual, preliminary, target, planned or unconfirmed, and linked to where it comes from.") +
f'''<section id="about"><h2>About this guide</h2><p>An independent guide to investing in Jizzakh region. It is not run, funded or approved by a government body.</p><p>Figures are taken from named sources. Where a figure is missing, the page says so. Where sources disagree, the disagreement is listed below.</p><p class="meta">Updated 1 January 2027: new navigation, Why Jizzakh page, water-use tax correction.</p></section>\n<section class="white"><h2>Where sources disagree or fall short</h2>{table(["Subject","Problem"],[
["Road distances","We show 180 km to Tashkent and 90 km to Samarkand. The same page also gives 203 km to Tashkent, and a 2011 UNDP guide gives 186 km and 95 km."],
["Land by zone","The ministry presentation with zone totals is undated."],
["Sharaf Rashidov zone","118 ha in a December 2025 report, 158 ha in the brochure."],
["Regional product 2025","The preliminary release of January 2026 gave 53.0 trillion soum and 8.2% growth. The database updated on 13 November 2026 gives 64.5 trillion and 8.0%. We use the newer figures."],
["Exports 2025","The presidential briefing of 30 January 2026 gave $285 million. The statistics database, updated on 15 July 2026, gives $279.3 million. We use the database figure on every page."],
["Water-use tax","Some guides still list water-use relief. The text of law ORQ-1108 removes it for new cases from 1 January 2026, and that text is followed here."],
["Zone tax bands","Land and property relief and profit tax relief use different bands. A ministry web page showed bands that differ again."],
["ADM Jizzakh brands","Earlier text named Kia, Chery and Haval; the cited article names Chery, Haval and Changan. Brands are left out."],
["JAH (automotive wiring)","Removed: the article previously cited does not mention the company."],
["Waste-to-energy output","The source gives 110 million kWh with a unit error and does not say it is per year."],
["Landfill gas project","A May 2023 announcement gave a $6.6 million grant; the October 2024 agreement gives $6.2 million over four years. A January 2025 report says work would run until December 2026. Completion is not confirmed."]])}</section>
<section><h2>All sources</h2>{table(["Source","Published","Last checked"],srows)}<p class="meta">Last update: 1 January 2027.</p></section>''')

# ---------- 404, other languages, sitemap
links = "".join(f'<li><a href="/investjizzakh/en/{s}/">{n}</a></li>' for s,n in PAGES)
(R/"404.html").write_text(f'<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><link rel="icon" href="data:,"><meta name="robots" content="noindex"><title>Page not found: Invest in Jizzakh</title><link rel="stylesheet" href="/investjizzakh/assets/site.css?v={ver("site.css")}"></head><body><main><div class="pagehead"><h1>Page not found</h1><p class="lead">The address may be old or mistyped. Start from one of these pages.</p><ul><li><a href="/investjizzakh/en/">Home</a></li>{links}</ul></div></main></body></html>')
sys.path.insert(0, str(R/"build"))
import languages
missing = set()
languages.build(BASE, CONTACT, missing)
for m in sorted(missing): print("untranslated", m)
print("built", len(languages.SLUGS) * len(languages.CODES), "pages")
