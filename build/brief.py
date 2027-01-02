"""Prints assets/car-parts-brief.pdf (two A4 pages) with headless Chrome. Figures match en/car-parts/."""
import json, subprocess, tempfile
from html import escape
from pathlib import Path
R = Path(__file__).resolve().parent.parent
S = json.loads((R/"data"/"sources.json").read_text(encoding="utf-8"))
SITE = "https://sobirbe.github.io/investjizzakh/en/"
used = []
def s(*keys):
    for k in keys:
        if k not in used: used.append(k)
    return "<sup>" + ", ".join(str(used.index(k)+1) for k in keys) + "</sup>"
def table(head, rows, cls=""):
    return f'<table class="{cls}"><tr>' + "".join(f"<th>{h}</th>" for h in head) + "</tr>" + "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows) + "</table>"

p1 = f"""<h1>Car parts in Jizzakh: a screening brief</h1>
<p class="sub">For investors weighing a parts plant. 2 January 2027. Prepared by an independent platform, not a government body.</p>
<ul class="key">
<li>Uzbekistan imported <b>$1.54 billion</b> of car parts in 2025, up from $1.26 billion in 2024. China supplied 37% and South Korea 30%.{s('c8708','c8708y','c8708p')}</li>
<li>Brakes, shock absorbers and suspension are worth studying first. This is our reading of the figures, not official advice.</li>
<li>Plastic trim, seats, rubber seals and body panels already have makers in the Jizzakh zone.{s('admgrp')}</li>
<li>Neither BYD nor ADM has published, in anything we found, which parts and volumes it wants to buy locally.</li></ul>
<h2>Largest imports, 2025</h2>
""" + table(["Product (customs group 8708)","USD million"], [["Gearboxes and parts","439.9"],["Other parts and accessories","242.8"],["Body parts, except bumpers, glass and seat belts","191.9"],["Brakes and parts","139.8"],["Steering systems","118.1"],["Wheels and parts","107.5"],["Drive axles","106.9"],["Suspension","70.3"]], "num") + f"""<p class="note">Engines, tyres, batteries, glass and seats are counted in other customs groups.{s('c8708')}</p>
<h2>Where a new plant could fit</h2>
""" + table(["Product","Demand and current supply","Our reading"], [
["Gearboxes, steering, drive axles", f"$665 million imported. ADM imports its gearboxes; we found no maker in Jizzakh.{s('c8708','autos')}", "Largest gap, hardest to enter. Realistic for an existing carmaker supplier."],
["Brakes, shock absorbers, suspension", f"$210 million of brakes and suspension imported. ADM imports shock absorbers and suspension parts; shock absorbers are on the list of planned local production.{s('autos','reg')}", "Study first. Repair shops could buy these parts as well as carmakers."],
["Lithium-ion batteries", f"$423 million imported for all uses, almost all from China.{s('c8507')}", "Not a measure of car demand: the figure also covers uses such as power storage."],
["Body panels", f"$192 million of body parts imported. ADM Stamping can press 120,000 sets a year.{s('admgrp')}", "Avoid, unless another carmaker orders from you."],
["Plastic trim, seats, rubber seals", f"Three makers already supply these parts in the Jizzakh zone.{s('admgrp')}", "Crowded if you sell only to ADM. Ask BYD what it still imports."]])

p2 = f"""<h2 class="first">Who could buy</h2>
""" + table(["Carmaker","Cars, Jan to Oct 2026","Share"], [["UzAuto Motors (outside Jizzakh)","325,782","79.3%"],["ADM Jizzakh","41,764","10.2%"],["BYD Uzbekistan Factory, Jizzakh","31,541","7.7%"],["Asaka Motors","11,774","2.9%"]], "num3") + f"""<p class="note">{s('car10')} The two Jizzakh carmakers together made about 18% of national output.</p>
<ul><li>BYD works with 12 local companies making nearly 200 types of parts, and aims for at least 40% local content.{s('byduza')}</li>
<li>ADM reported local content above 40% in September 2026. It still imported engines, gearboxes, shock absorbers and suspension parts in March 2026.{s('anh','autos')}</li></ul>
<h2>Rules to know</h2>
<ul><li>Makers of electric and hybrid cars pay no customs duty on listed imported parts until 1 January 2030, so you will be compared with duty-free imports.{s('evlaw')}</li>
<li>Those carmakers must source glass, seats, plastic parts, door trim, dashboards and bumpers locally within 36 months of starting a project.{s('evlaw')}</li>
<li>Check the duty for each customs code and any current relief before you rely on a rate.{s('gaz27','tlaw')}</li></ul>
<h2>Risks</h2>
<ul><li>Factories run below capacity: ADM can build 100,000 cars a year and made 41,764 in ten months of 2026. Plans are not orders.{s('admj','car10')}</li>
<li>Reports of the number of BYD suppliers differ: about 20 in October 2026, 12 in December.{s('bydloc','byduza')}</li></ul>
<h2>Before you invest, ask each carmaker</h2>
<ol><li>Which parts will you buy locally, in what volumes, and from what date?</li>
<li>What certificates and tests do you require, and how long does approval take?</li>
<li>Who handles purchasing, and what is the smallest order?</li></ol>
<p><b>Next step:</b> send an enquiry at <a href="{SITE}invest/#enquiry">{SITE}invest/</a></p>"""

refs = "<h2>Sources</h2><ol class='refs'>" + "".join(f'<li><a href="{escape(S[k][0])}">{escape(S[k][1])}, {escape(S[k][2])}</a></li>' for k in used) + "</ol>"
fonts = (R/"assets"/"fonts").as_uri()
face = "".join(f"@font-face{{font-family:{f};font-weight:{w};src:url({fonts}/{n}.woff2)}}" for f,w,n in [("Plex",400,"ibm-plex-sans-latin-400-normal"),("Plex",600,"ibm-plex-sans-latin-600-normal"),("PlexC",700,"ibm-plex-sans-condensed-latin-700-normal")])
css = face + """@page{size:A4;margin:13mm 15mm}body{margin:0;color:#261d2c;font:10pt/1.4 Plex,sans-serif}
h1{font:700 25pt/1.05 PlexC,sans-serif;margin:0 0 4pt}h2{font:700 14pt/1.1 PlexC,sans-serif;margin:11pt 0 5pt;border-bottom:1pt solid #261d2c;padding-bottom:2pt}
h2.first{margin-top:0}p{margin:0 0 5pt}ul,ol{margin:0 0 5pt;padding-left:14pt}li{margin-bottom:2pt}a{color:#93264a}.sub,.note{color:#5d5662;font-size:8.5pt}
table{width:100%;border-collapse:collapse;font-size:9pt;margin-bottom:4pt}th,td{text-align:left;vertical-align:top;border-bottom:.5pt solid #c3c4b4;padding:2.5pt 6pt 2.5pt 0}
table.num td:last-child,table.num th:last-child,table.num3 td+td,table.num3 th+th{text-align:right;padding-right:0}sup{font-size:6.5pt;color:#93264a}
.page2{break-before:page}.refs{font-size:8pt;columns:2;column-gap:14pt}.refs li{break-inside:avoid}"""
doc = f'<!doctype html><html lang="en"><meta charset="utf-8"><title>Car parts in Jizzakh: a screening brief</title><style>{css}</style>{p1}<div class="page2">{p2}{refs}</div></html>'
with tempfile.TemporaryDirectory() as d:
    f = Path(d)/"brief.html"; f.write_text(doc, encoding="utf-8")
    subprocess.run(["google-chrome","--headless","--no-sandbox","--disable-gpu","--no-pdf-header-footer","--allow-file-access-from-files",f"--print-to-pdf={R/'assets'/'car-parts-brief.pdf'}",f.as_uri()], check=True, capture_output=True)
