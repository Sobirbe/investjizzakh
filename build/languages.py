"""Writes ru/, uz/ and zh/ from the English pages and data/i18n/*.json."""
import hashlib, json, re, sys, urllib.parse
from pathlib import Path
from bs4 import BeautifulSoup
sys.path.insert(0, str(Path(__file__).parent))
from i18n import units, encode, norm, letters, ATTRS

R = Path(__file__).resolve().parent.parent
CODES = {"en": "en", "ru": "ru", "uz": "uz", "zh": "zh-Hans"}
NAMES = {"en": "English", "ru": "Русский", "uz": "Özbekça", "zh": "中文"}
OPP = json.loads((R / "data" / "opportunities.json").read_text(encoding="utf-8"))
SLUGS = ["", "why", "economy", "map", "opportunities"] + ["opportunities/pq35", "districts"] + ["districts/" + k for k in json.loads((R / "data" / "district_stats.json").read_text(encoding="utf-8"))] + ["opportunities/" + o["id"].lower() for o in OPP["items"]] + ["land", "investors", "sectors", "imports", "suppliers", "exports", "feasibility", "feasibility/cable", "feasibility/brakes-suspension", "feasibility/basalt-wool", "market", "car-parts", "electrical", "costs", "calculators", "invest", "sources"]
MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
RU_M = "января февраля марта апреля мая июня июля августа сентября октября ноября декабря".split()
RU_N = "январь февраль март апрель май июнь июль август сентябрь октябрь ноябрь декабрь".split()
UZ_M = "yanvar fevral mart aprel may iyun iyul avgust sentyabr oktyabr noyabr dekabr".split()
WORDS = {  # en: (ru, uz, zh)
 "undated": ("без даты", "sanasiz", "未注明日期"),
 "search extract only": ("только по фрагменту поиска", "faqat qidiruv parçasi böyiça", "仅见搜索摘录"),
 "not opened: page failed to load": ("не открыто: страница не загрузилась", "oçilmadi: sahifa yuklanmadi", "未能打开：页面无法加载"),
 "ZRU-598, as amended": ("ЗРУ-598 с изменениями", "ÖRQ-598, özgartirişlar bilan", "ZRU-598 号法律（经修订）")}
JS = {  # key: (en, ru, uz, zh)
 "count": ("{n} of {t} shown", "Показано {n} из {t}", "{t} tadan {n} tasi körsatildi", "显示 {n}/{t}"),
 "none": (". Change a filter to see more.", ". Измените фильтр.", ". Filtrni özgartiring.", "。请更改筛选条件。"),
 "req": (" (required)", " (обязательно)", " (majburiy)", "（必填）"),
 "fill": ("Fill in this field.", "Заполните это поле.", "Bu maydonni töldiring.", "请填写此项。"),
 "email": ("Enter an email such as name@company.com.", "Введите адрес вида name@company.com.", "name@company.com kabi manzil kiriting.", "请输入邮箱，例如 name@company.com。"),
 "num": ("Enter a number of 0 or more.", "Введите число не меньше 0.", "0 yoki undan katta son kiriting.", "请输入不小于 0 的数字。"),
 "check": ("Check the marked fields.", "Проверьте отмеченные поля.", "Belgilangan maydonlarni tekşiring.", "请检查标出的项目。"),
 "opening": ("Opening your email app. Send the message from there.", "Открывается почтовая программа. Отправьте письмо из неё.", "Poçta dasturi oçilmoqda. Xatni öşa yerdan yuboring.", "正在打开邮件应用，请在其中发送。"),
 "subject": ("Investment enquiry: Jizzakh", "Инвестиционный запрос: Джизак", "Investitsiya sörovi: Jizzax", "投资咨询：吉扎克"),
 "copyfail": ("Copy failed. Use Open in email.", "Не удалось скопировать. Нажмите «Открыть в почте».", "Nusxalab bölmadi. «Poçtada oçiş» tugmasidan foydalaning.", "复制失败，请使用“在邮件中打开”。"),
 "copied": ("Copied", "Скопировано", "Nusxalandi", "已复制"),
 "approx": (" (approximate)", " (приблизительно)", " (taxminan)", "（近似位置）")}
IDX = {"en": 0, "ru": 1, "uz": 2, "zh": 3}
TPL = ["Name", "Company", "Country", "Email", "Project", "Sector", "Investment range (USD)", "Land needed (ha)", "Power needed (MW)", "Timing", "Message"]

def date(s, l):
    if l == "en": return s
    i = IDX[l] - 1
    for k, v in WORDS.items(): s = s.replace(k, v[i])
    def mon(m): return next(n for n, x in enumerate(MONTHS) if m.startswith(x))
    def full(m):
        d, n, y = int(m[1]), mon(m[2]), m[3]
        return [f"{d} {RU_M[n]} {y}", f"{d}-{UZ_M[n]}, {y}", f"{y}年{n+1}月{d}日"][i]
    def month(m):
        n, y = mon(m[1]), m[2]
        return [f"{RU_N[n]} {y}", f"{y}-yil {UZ_M[n]}", f"{y}年{n+1}月"][i]
    s = re.sub(r"Jan–Sep (\d{4})", lambda m: [f"январь–сентябрь {m[1]}", f"{m[1]}-yil yanvar–sentyabr", f"{m[1]}年1–9月"][i], s)
    s = re.sub(r"\b(\d{1,2}) (" + "|".join(MONTHS) + r")[a-z]* (\d{4})", full, s)
    s = re.sub(r"\b(" + "|".join(MONTHS) + r")[a-z]* (\d{4})", month, s)
    s = re.sub(r"\bfrom (?=.*\d)", ["с ", "amalda: ", "起始："][i], s)
    return s.replace("operating since ", ["работает с ", "işlayapti: ", "投运："][i])

def number(s, l):
    if l in ("ru", "uz") and re.fullmatch(r"≈?\$?\d[\d,]*(\.\d+)?%?", s):
        return s.replace(",", "\u00a0").replace(".", ",")
    return s

def extra(l):
    """Translations carried in data/opportunities.json."""
    i = IDX[l]
    dec = json.loads((R / "data" / "decree.json").read_text(encoding="utf-8"))
    pairs = list(dec["districts"].values())
    for x in dec["items"]:
        pairs += [x["title"], [f"{x['id']} · {m}" for m in x["mahalla"]]]
    pairs += [x["name"] for x in json.loads((R / "data" / "imports.json").read_text(encoding="utf-8"))["items"]]
    pairs += list(json.loads((R / "data" / "districts_text.json").read_text(encoding="utf-8")).values())
    for k, n in dec["districts"].items():
        if k != "city": pairs.append([f"{n[0]} district", f"{n[1]} район", f"{n[2]} tumani", n[3]])
    fz = json.loads((R / "data" / "feasibility.json").read_text(encoding="utf-8"))
    pairs += list(fz["common"].values())
    for b in fz["briefs"]:
        pairs += [b["title"], b["verdict"]] + b["unk"] + b["chk"] + [c for r in b["rows"] for c in r[:2]]
    sup = json.loads((R / "data" / "suppliers.json").read_text(encoding="utf-8"))
    pairs += list(sup["text"].values())
    for x in sup["own"] + sup["dir"]:
        pairs += [x["what"]] + ([x["note"]] if "note" in x else [])
    ex = json.loads((R / "data" / "exports.json").read_text(encoding="utf-8"))
    pairs += list(ex["text"].values()) + [x["name"] for x in ex["countries"] + ex["goods"]]
    pairs += list(OPP["sectors"].values()) + list(OPP["districts"].values())
    for o in OPP["items"]:
        pairs += [x for x in (o["title"], o["capacity"], o["note"], o["report"]) if x]
        if o["mahalla"]: pairs.append(o["mahalla"] + [o["mahalla"][0]])
        pairs.append([o["id"]] * 4)
        pairs.append([f"{o['id']} · {t}" for t in o["title"]])
    return {w.format(p[0]): w.format(p[i]) for p in pairs for w in ("{}", "<0>{}</0>")}

def switcher(cur, slug):
    up = "../" * (slug.count("/") + 2 if slug else 1)
    tail = slug + "/" if slug else ""
    return '<div class="lang">' + "".join(
        f'<a href="{up}{l}/{tail}" lang="{c}" hreflang="{c}"{" aria-current=\"true\"" if l == cur else ""}>{NAMES[l]}</a>'
        for l, c in CODES.items()) + "</div>"

def build(base, contact, missing):
    for slug in SLUGS:
        tail = slug + "/" if slug else ""
        english = (R / "en" / tail / "index.html").read_text(encoding="utf-8")
        alts = "".join(f'<link rel="alternate" hreflang="{c}" href="{base}{l}/{tail}">' for l, c in CODES.items())
        alts += f'<link rel="alternate" hreflang="x-default" href="{base}en/{tail}">'
        english = re.sub(r'(<link rel="alternate"[^>]*>)+', lambda m: alts, english)
        english = re.sub(r'<div class="lang">.*?</div>', "", english)
        for l in CODES:
            html = english
            if l != "en":
                D = json.loads((R / "data" / "i18n" / f"{l}.json").read_text(encoding="utf-8"))
                D = {**extra(l), **D}
                def tr(s):
                    if s in D: return D[s]
                    d = date(s, l)
                    if d == s and letters(s): missing.add((l, s))
                    return d
                soup = BeautifulSoup(english, "html.parser")
                for o in soup.select("#filters option"):
                    if o.get("value") is None: o["value"] = o.get_text()
                for kind, n in list(units(soup)):
                    if kind == "text":
                        s = norm(n)
                        new = tr(s) if letters(s) else number(s, l)
                        if new != s: n.replace_with(str(n).replace(n.strip(), new))
                        continue
                    s, kept, wraps = encode(n)
                    if not letters(s):
                        if n.string and number(s, l) != s: n.string = number(s, l)
                        continue
                    t = tr(s)
                    if t == s: continue
                    def start(i):
                        w = wraps[i]
                        attrs = "".join(f' {k}="{" ".join(v) if isinstance(v, list) else v}"'.replace("&", "&amp;") for k, v in w.attrs.items())
                        return f"<{w.name}{attrs}>"
                    t = re.sub(r"<(\d+)>", lambda m: start(int(m[1])), t)
                    t = re.sub(r"</(\d+)>", lambda m: f"</{wraps[int(m[1])].name}>", t)
                    t = re.sub(r"⟦(\d+)⟧", lambda m: str(kept[int(m[1])]), t)
                    n.clear()
                    for c in list(BeautifulSoup(t, "html.parser").contents): n.append(c)
                for a in soup.select("a.src"): a.string = date(a.get_text(), l)
                for x in soup.select("span.tag"): x.string = D.get(x.get_text(), x.get_text())
                for el in soup.find_all(True):
                    for a in ATTRS:
                        if el.get(a) and letters(el[a]) and a != "data-n": el[a] = tr(el[a])
                    if el.name == "meta" and (el.get("name") == "description" or el.get("property") in ("og:title", "og:description")):
                        el["content"] = tr(el["content"])
                    if el.name == "meta" and el.get("property") == "og:url": el["content"] = f"{base}{l}/{tail}"
                    if el.name == "link" and el.get("rel") == ["canonical"]: el["href"] = f"{base}{l}/{tail}"
                soup.html["lang"] = CODES[l]
                pts = soup.find("script", id="pts")
                if pts:
                    P = json.loads(pts.string)
                    for p in P:
                        li = f"<0>{p[2]}</0><1>{p[0]:.2f}° N, {p[1]:.2f}° E</1>"
                        p[2] = re.sub(r"</?0>", "", D.get(li, li).split("<1>")[0])
                    pts.string = json.dumps(P, ensure_ascii=False)
                mail = soup.select_one('a[href^="mailto:"]')
                if mail:
                    body = "".join(f"{D.get(x, D.get(x + ' (required)', x)).split(' (обязательно)')[0].split(' (majburiy)')[0].split('（必填）')[0]}:\n" for x in TPL)
                    mail["href"] = f"mailto:{contact}?subject={urllib.parse.quote(JS['subject'][IDX[l]])}&body={urllib.parse.quote(body)}"
                html = str(soup)
            strings = json.dumps({k: v[IDX[l]] for k, v in JS.items()}, ensure_ascii=False)
            html = html.replace('<a class="ask"', switcher(l, slug) + '<a class="ask"', 1)
            html = re.sub(r'<script id="i18n".*?</script>', "", html)
            if l == "zh":
                html = html.replace("</header>", '<p class="mt">本页面由机器翻译，尚未经母语人士审校。如有出入，请以<a href="' + "../" * (slug.count("/") + 2 if slug else 1) + "en/" + tail + '">英文版</a>为准。</p></header>', 1)
            html = re.sub(r'(<script [^>]*assets/site\.js[^>]*>)', lambda m: f'<script id="i18n" type="application/json">{strings}</script>' + m[1], html)
            if l == "uz": html = html.replace("\u02bc", "\u2019")  # the site font has no U+02BC, which left a gap inside words
            d = R / l / tail
            d.mkdir(parents=True, exist_ok=True)
            (d / "index.html").write_text(html, encoding="utf-8")

    urls = [f"{l}/{s + '/' if s else ''}" for l in CODES for s in SLUGS]
    (R / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(f"<url><loc>{base}{u}</loc></url>\n" for u in [""] + urls) + "</urlset>\n", encoding="utf-8")
    intro = {"en": ("Invest in Jizzakh", "Independent guide, not a government website"), "ru": ("Инвестиции в Джизак", "Независимый справочник, не сайт госоргана"),
             "uz": ("Jizzaxga investitsiya", "Mustaqil qöllanma, davlat sayti emas"), "zh": ("投资吉扎克", "独立指南，非政府网站")}
    links = "".join(f'<li><a href="{l}/" lang="{c}" hreflang="{c}"><b>{NAMES[l]}</b><span>{intro[l][0]}. {intro[l][1]}</span></a></li>' for l, c in CODES.items())
    alts = "".join(f'<link rel="alternate" hreflang="{c}" href="{base}{l}/">' for l, c in CODES.items())
    (R / "index.html").write_text(f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><link rel="icon" href="data:,">
<title>Invest in Jizzakh: choose a language</title><meta name="description" content="Independent guide to investing in Jizzakh, Uzbekistan, in English, Russian, Uzbek and Chinese.">
<link rel="canonical" href="{base}">{alts}<link rel="alternate" hreflang="x-default" href="{base}en/">
<meta property="og:type" content="website"><meta property="og:url" content="{base}"><meta property="og:title" content="Invest in Jizzakh"><meta property="og:description" content="Independent guide to investing in Jizzakh, Uzbekistan.">
<link rel="stylesheet" href="assets/site.css?v={hashlib.sha1((R/"assets"/"site.css").read_bytes()).hexdigest()[:8]}"></head>
<body><main><div class="pagehead"><h1>Invest in Jizzakh</h1><p class="lead">Choose a language. Independent guide, not a government website.</p></div>
<section><ul class="choose">{links}</ul></section></main></body></html>''', encoding="utf-8")
