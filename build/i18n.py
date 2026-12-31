"""Splits built English pages into translatable units and rebuilds them in other languages."""
import json, re
from bs4 import BeautifulSoup, NavigableString, Comment, Doctype

INLINE = {"a", "strong", "b", "br", "span", "small", "em", "sup"}
ATTRS = ("aria-label", "alt", "data-l", "data-n")
letters = lambda s: re.search(r"[A-Za-z]", re.sub(r"<[^>]*>|⟦\d+⟧", "", s))
norm = lambda s: re.sub(r"\s+", " ", s).strip()

def keep(el):
    """Elements carried over untouched as a placeholder (translated on their own)."""
    c = el.get("class") or []
    return el.name == "br" or "src" in c or "tag" in c or "err" in c or el.name == "b" and el.parent.name == "th"

def encode(el):
    kept, wraps = [], []
    def walk(node):
        out = ""
        for ch in node.children:
            if isinstance(ch, NavigableString):
                out += str(ch)
            elif keep(ch):
                kept.append(ch); out += f"⟦{len(kept)-1}⟧"
            else:
                i = len(wraps); wraps.append(ch); out += f"<{i}>{walk(ch)}</{i}>"
        return out
    return norm(walk(el)), kept, wraps

def is_unit(el):
    if el.name in ("html", "head", "body", "script", "style"): return False
    if not all(d.name in INLINE for d in el.find_all(True)): return False
    return any(isinstance(c, NavigableString) and c.strip() for c in el.children) or \
        any(getattr(c, "name", "") in ("strong", "span", "a") for c in el.children) and el.name in ("p", "li", "dd", "th")

def units(soup):
    """Yields ('el', element) or ('text', string node) in document order."""
    done = set()
    def visit(el):
        if el.name in ("script", "style"): return
        if "src" in (el.get("class") or []): return
        if el.name not in INLINE | {"div"} or el.name in ("a", "span", "small"):
            pass
        if is_unit(el):
            yield ("el", el); return
        for c in list(el.children):
            if isinstance(c, NavigableString):
                if not isinstance(c, (Comment, Doctype)) and c.strip(): yield ("text", c)
            else:
                yield from visit(c)
    yield from visit(soup.html)

def strings(html):
    soup = BeautifulSoup(html, "html.parser")
    out = []
    for kind, n in units(soup):
        s = encode(n)[0] if kind == "el" else norm(n)
        if letters(s): out.append(s)
    for el in soup.find_all(True):
        out += [el[a] for a in ATTRS if el.get(a) and letters(el[a])]
        if el.name == "meta" and el.get("name") == "description" or el.get("property") in ("og:title", "og:description"):
            out.append(el["content"])
    return out
