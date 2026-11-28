"""Exports every piece of visible text on the website, page by page, into
tools/content.json. tools/make_content_doc.js turns that into the client Word document.

Run (after `python build.py`):
    python tools/export_content.py
    node tools/make_content_doc.js
Each text item gets a stable-ish ID (e.g. HOME-07) so the client can refer to it.
"""
import json
import re
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / "site"
LIVE = "https://biomerck-pharma-site.vercel.app"

PAGES = [  # (file, code, name)
    ("index.html", "HOME", "Home"),
    ("about.html", "ABOUT", "About Us"),
    ("organogram.html", "ORG", "Company › Organogram"),
    ("growth.html", "GROW", "Company › Growth Trend"),
    ("achievements.html", "ACH", "Company › Achievements"),
    ("projects.html", "PROJ", "Company › Major Projects"),
    ("distribution.html", "DIST", "Company › Distribution Network"),
    ("pipeline.html", "PIPE", "Company › Future Pipeline"),
    ("products.html", "CAT", "Products (catalogue page)"),
    ("partners.html", "PART", "Partners"),
    ("careers.html", "CAR", "Careers"),
    ("media.html", "MEDIA", "Media (Events & Gallery)"),
    ("contact.html", "CON", "Contact Us"),
    ("404.html", "NF", "Page Not Found (shown for broken links)"),
]

VOID = {"img", "br", "hr", "input", "meta", "link", "source", "area", "col", "wbr"}


class Node:
    def __init__(self, tag, attrs, parent=None):
        self.tag, self.attrs, self.parent, self.children = tag, dict(attrs), parent, []

    @property
    def cls(self):
        return set((self.attrs.get("class") or "").split())

    def text(self):
        out = []
        for c in self.children:
            if isinstance(c, str):
                out.append(c)
            elif not skip(c):
                out.append(" " + c.text() + " ")
        return re.sub(r"\s+", " ", "".join(out)).strip()

    def own_text(self):
        return re.sub(r"\s+", " ", "".join(c for c in self.children if isinstance(c, str))).strip()

    def find(self, pred):
        if pred(self):
            return self
        for c in self.children:
            if isinstance(c, Node):
                r = c.find(pred)
                if r:
                    return r
        return None


class TreeBuilder(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.root = Node("root", {})
        self.cur = self.root

    def handle_starttag(self, tag, attrs):
        n = Node(tag, attrs, self.cur)
        self.cur.children.append(n)
        if tag not in VOID:
            self.cur = n

    def handle_startendtag(self, tag, attrs):
        self.cur.children.append(Node(tag, attrs, self.cur))

    def handle_endtag(self, tag):
        n = self.cur
        while n is not None and n.tag != tag:
            n = n.parent
        if n is not None and n.parent is not None:
            self.cur = n.parent

    def handle_data(self, data):
        self.cur.children.append(data)


def parse(path):
    b = TreeBuilder()
    b.feed(path.read_text(encoding="utf-8"))
    return b.root


SKIP_CLASSES = {"visually-hidden", "subnav", "breadcrumb", "bars", "monogram", "avatar", "leader-card__quote",
                "org-link", "hero__orb", "hero__ring", "region-bar", "lightbox", "pillar__icon", "area-card__icon",
                "stat__icon", "why-item__icon", "float-card__icon", "nav-toggle", "nav-scrim", "nav-close-row",
                "chart-card__note"}
SKIP_TAGS = {"svg", "script", "style", "img", "option", "select", "input", "textarea", "nav"}
GENERATED = {"areas": "Therapy-area cards", "product-grid": "Product cards", "filter-row": "Therapy-area filter buttons",
             "hero__visual": "Product box pictures"}


def skip(n):
    return (n.tag in SKIP_TAGS or n.attrs.get("aria-hidden") == "true" or (n.cls & SKIP_CLASSES)
            or n.attrs.get("id") in ("catalogue",))


def kind(n):
    c = n.cls
    if "eyebrow" in c:
        return "Small label above heading"
    if n.tag == "h1":
        return "Main page heading"
    if n.tag == "h2":
        return "Section heading"
    if n.tag in ("h3", "h4"):
        return "Card / sub-heading"
    if n.tag == "a" and ("btn" in c or "link-arrow" in c or "quick-link" in c):
        return "Button (CTA)"
    if n.tag == "button" and "btn" in c:
        return "Button (CTA)"
    if n.tag == "button":
        return "Button"
    if n.tag == "a":
        return "Link"
    if "lead" in c:
        return "Intro paragraph"
    if "sample-note" in c:
        return "Sample-site note (remove for a real site)"
    if n.tag == "tr":
        return "Table row"
    if n.tag == "li":
        return "List item"
    if n.tag == "label":
        return "Form field label"
    if n.parent is not None and n.parent.tag == "blockquote":
        return "Quote paragraph"
    if c & {"stat__num", "tile__num", "region__num"}:
        return "Number"
    if c & {"stat__label", "tile__label"}:
        return "Number label"
    if n.tag == "p":
        return "Paragraph"
    return "Short text"


BLOCK_TAGS = {"h1", "h2", "h3", "h4", "p", "li", "tr", "label", "dt", "dd", "figcaption"}


def target_of(n, page_file):
    href = n.attrs.get("href")
    if not href:
        return ""
    if href.startswith("mailto:"):
        return "opens email to " + href[7:].split("?")[0]
    if href.startswith("tel:"):
        return "calls " + href[4:]
    if href == "#":
        return "link not set yet (add the real address)"
    if href.startswith("#"):
        return "jumps to section on this page"
    h = href.replace("../", "").lstrip("/")
    names = {f: name for f, _, name in PAGES}
    base = h.split("?")[0].split("#")[0]
    label = names.get(base, base)
    if "?category=" in h:
        label += " (filtered to " + h.split("?category=")[1] + ")"
    if "?product=" in h:
        label += " (product pre-selected)"
    if "?topic=" in h:
        label += " (topic pre-selected)"
    return "goes to " + label


def collect(node, page_file, items, notes):
    for c in node.children:
        if isinstance(c, str) or skip(c):
            continue
        cls = c.cls
        gen = next((v for k, v in GENERATED.items() if k in cls), None)
        if gen:
            if gen not in notes:
                notes.append(gen)
                items.append({"kind": "Auto-generated", "text": f"{gen}: these come from the product list. "
                              "To change them, edit the product in the Products part of this document.", "auto": True})
            continue
        is_cta = (c.tag == "a" and (cls & {"btn", "link-arrow", "quick-link"})) or (c.tag == "button" and "btn" in cls)
        is_block = c.tag in BLOCK_TAGS or is_cta or (c.tag in ("span", "div", "strong", "a", "small") and c.own_text())
        if c.tag == "li" and c.find(lambda x: x is not c and isinstance(x, Node) and x.tag in ("ul", "ol")):
            is_block = False
        if is_block:
            txt = c.text()
            if txt:
                item = {"kind": kind(c), "text": txt}
                if is_cta or c.tag == "a":
                    item["target"] = target_of(c, page_file)
                if c.tag == "tr":
                    cells = [x.text() for x in c.children if isinstance(x, Node) and x.tag in ("td", "th")]
                    item["text"] = " | ".join(cells)
                    if all(x.tag == "th" for x in c.children if isinstance(x, Node)):
                        item["kind"] = "Table header row"
                items.append(item)
            continue
        collect(c, page_file, items, notes)


def section_name(sec, i):
    h = sec.find(lambda x: isinstance(x, Node) and x.tag in ("h1", "h2"))
    lid = sec.attrs.get("aria-labelledby")
    if lid:
        el = sec.find(lambda x: isinstance(x, Node) and x.attrs.get("id") == lid)
        if el:
            return el.text()
    if sec.attrs.get("aria-label"):
        return sec.attrs["aria-label"]
    if h:
        return h.text()
    return f"Section {i}"


def extract_page(path, code):
    root = parse(path)
    main = root.find(lambda x: x.tag == "main")
    sections, n, notes = [], 0, []
    tops = [c for c in main.children if isinstance(c, Node) and not skip(c)]
    for i, sec in enumerate(tops, 1):
        items = []
        collect(sec, path.name, items, notes)
        if sec.find(lambda x: isinstance(x, Node) and "bars" in x.cls):
            items.append({"kind": "Chart", "text": "Bar chart of yearly sales. The numbers are in the table rows below "
                          "(change those to change the chart).", "auto": True})
        if not items:
            continue
        for it in items:
            if not it.get("auto"):
                n += 1
                it["id"] = f"{code}-{n:02d}"
            else:
                it["id"] = "—"
        name = "Top banner" if i == 1 and sec.find(lambda x: isinstance(x, Node) and x.tag == "h1") else section_name(sec, i)
        sections.append({"name": name, "items": items})
    title = re.search(r"<title>(.*?)</title>", path.read_text(encoding="utf-8")).group(1)
    desc = re.search(r'<meta name="description" content="(.*?)"', path.read_text(encoding="utf-8")).group(1)
    return {"title": title.replace("&amp;", "&"), "description": desc.replace("&amp;", "&"), "sections": sections}


def extract_shared():
    root = parse(SITE / "index.html")
    out, n = [], 0
    for label, pred in [
        ("Top bar (thin strip above the menu)", lambda x: "topbar" in x.cls),
        ("Main menu", lambda x: x.tag == "header"),
        ("Footer (bottom of every page)", lambda x: x.tag == "footer"),
    ]:
        node = root.find(pred)
        items = []
        if label == "Main menu":  # nav is skipped by default; read it explicitly
            for a in iter_nodes(node):
                if a.tag in ("a", "button") and a.text() and ("nav__link" in a.cls or "nav__toggle" in a.cls or "btn" in a.cls):
                    items.append({"kind": "Menu item" if "btn" not in a.cls else "Button (CTA)", "text": a.text(),
                                  "target": target_of(a, "index.html")})
                if a.tag == "a" and a.parent is not None and a.parent.tag == "li" and "dropdown" in a.parent.parent.cls:
                    sub = a.find(lambda x: isinstance(x, Node) and x.tag == "span")
                    main_txt = a.own_text()
                    items.append({"kind": "Drop-down item", "text": main_txt + (f" (description: {sub.text()})" if sub else ""),
                                  "target": target_of(a, "index.html")})
        else:
            collect(node, "index.html", items, [])
        for it in items:
            n += 1
            it["id"] = f"ALL-{n:02d}"
        out.append({"name": label, "items": items})
    return out


def iter_nodes(n):
    for c in n.children:
        if isinstance(c, Node):
            yield c
            yield from iter_nodes(c)


def main():
    data = json.loads((ROOT / "src" / "data" / "products.json").read_text(encoding="utf-8-sig"))
    cats = {c["id"]: c for c in data["categories"]}
    pages = []
    for f, code, name in PAGES:
        p = extract_page(SITE / f, code)
        p.update({"file": f, "code": code, "name": name, "url": f"{LIVE}/{'' if f == 'index.html' else f}"})
        pages.append(p)
    products = []
    for i, p in enumerate(data["products"], 1):
        products.append({
            "id": f"PRD-{i:02d}", "url": f"{LIVE}/products/{p['slug']}.html",
            "fields": [
                ("Brand name", p["name"]), ("Active ingredient(s)", p["generic"]),
                ("Therapy area", cats[p["category"]]["name"]), ("Dosage form", p["form"]),
                ("Strengths / pack sizes", ", ".join(p["strengths"])),
                ("Prescription status", "Prescription only (Rx)" if p["rx"] else "Supplement (no prescription)"),
                ("Tagline", p["tagline"]), ("Short description", p["summary"]),
                ("Indications (uses)", "; ".join(p["indications"])), ("Storage", p["storage"]),
                ("Featured on Home page?", "Yes" if p.get("featured") else "No"),
            ]})
    areas = [{"name": c["name"], "short": c.get("short", c["name"]), "desc": c["desc"]} for c in data["categories"]]
    out = {"live": LIVE, "shared": extract_shared(), "pages": pages, "products": products, "areas": areas}
    (ROOT / "tools" / "content.json").write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")
    total = sum(len(s["items"]) for p in pages for s in p["sections"]) + sum(len(s["items"]) for s in out["shared"])
    print(f"Exported {len(pages)} pages, {len(products)} products, {total} text items -> tools/content.json")


if __name__ == "__main__":
    main()
