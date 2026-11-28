"""Checks that every local link and image in site/ points to a file that exists.
Run after build:  python check_links.py
"""
import re
from pathlib import Path

site = Path(__file__).parent / "site"
bad, n = set(), 0
for f in site.rglob("*.html"):
    s = f.read_text(encoding="utf-8")
    for m in re.finditer(r'(?:href|src|data-full)="([^"#?]+)', s):
        u = m.group(1)
        if u.startswith(("http", "mailto:", "tel:", "data:")):
            continue
        t = (site / u.lstrip("/")) if u.startswith("/") else (f.parent / u)
        n += 1
        if not t.resolve().exists():
            bad.add(f"{f.relative_to(site)} -> {u}")
    # in-page anchors like about.html#story
    for m in re.finditer(r'href="([^"#]*\.html)#([\w-]+)"', s):
        target = (f.parent / m.group(1)).resolve()
        if target.exists() and f'id="{m.group(2)}"' not in target.read_text(encoding="utf-8"):
            bad.add(f"{f.relative_to(site)} -> {m.group(1)}#{m.group(2)} (missing anchor)")
print("links checked:", n)
print("broken:", len(bad))
for b in sorted(bad)[:30]:
    print("  ", b)
