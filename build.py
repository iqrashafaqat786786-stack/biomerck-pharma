"""Biomerck Pharma site builder (no installs needed; plain Python 3).

Run:  python build.py
It reads  src/  and writes the finished website into  site/  (the folder Vercel publishes).

- src/partials/   header.html, footer.html (shared on every page)
- src/pages/      one file per page. The first lines are a meta block:
                  <!--meta {"title": "...", "description": "...", "nav": "home"} -->
- src/data/       products.json (sample product catalogue)
- src/assets/     css, js, images (copied as-is)

Tokens you can use inside pages and partials:
  {{icon:name}}            inline SVG icon (see ICONS below)
  {{ROOT}}                 relative path back to the site root ("" or "../")
  {{FEATURED_PRODUCTS}}    product cards for featured products
  {{CATEGORY_CARDS}}       therapeutic-area cards
  {{HERO_PACKS}}           product boxes for the home hero
  {{PRODUCT_COUNT}} {{CATEGORY_COUNT}} {{YEAR}}
"""
import html
import json
import re
import shutil
from datetime import date
from pathlib import Path

ROOT_DIR = Path(__file__).parent
SRC = ROOT_DIR / "src"
OUT = ROOT_DIR / "site"
SITE_URL = "https://biomerkpharma.com"  # main address (client's Hostinger domain, spelled WITHOUT the c). Vercel copy: biomerck-pharma-site.vercel.app
BRAND = "Biomerck Pharma"

# Lucide-style stroke icons (24x24). ISC-licensed shapes, simplified.
ICONS = {
    "pill": '<path d="m10.5 20.5 10-10a4.95 4.95 0 1 0-7-7l-10 10a4.95 4.95 0 1 0 7 7Z"/><path d="m8.5 8.5 7 7"/>',
    "shield-plus": '<path d="M20 13c0 5-3.5 7.5-7.66 8.95a1 1 0 0 1-.67-.01C7.5 20.5 4 18 4 13V6a1 1 0 0 1 1-1c2 0 4.5-1.2 6.24-2.72a1.17 1.17 0 0 1 1.52 0C14.51 3.81 17 5 19 5a1 1 0 0 1 1 1z"/><path d="M9 12h6"/><path d="M12 9v6"/>',
    "shield-check": '<path d="M20 13c0 5-3.5 7.5-7.66 8.95a1 1 0 0 1-.67-.01C7.5 20.5 4 18 4 13V6a1 1 0 0 1 1-1c2 0 4.5-1.2 6.24-2.72a1.17 1.17 0 0 1 1.52 0C14.51 3.81 17 5 19 5a1 1 0 0 1 1 1z"/><path d="m9 12 2 2 4-4"/>',
    "stethoscope": '<path d="M11 2v2"/><path d="M5 2v2"/><path d="M5 3H4a2 2 0 0 0-2 2v4a6 6 0 0 0 12 0V5a2 2 0 0 0-2-2h-1"/><path d="M8 15a6 6 0 0 0 12 0v-3"/><circle cx="20" cy="10" r="2"/>',
    "droplet": '<path d="M12 22a7 7 0 0 0 7-7c0-2-1-3.9-3-5.5s-3.5-4-4-6.5c-.5 2.5-2 4.9-4 6.5C6 11.1 5 13 5 15a7 7 0 0 0 7 7z"/>',
    "wind": '<path d="M17.7 7.7a2.5 2.5 0 1 1 1.8 4.3H2"/><path d="M9.6 4.6A2 2 0 1 1 11 8H2"/><path d="M12.6 19.4A2 2 0 1 0 14 16H2"/>',
    "zap": '<path d="M4 14a1 1 0 0 1-.78-1.63l9.9-10.2a.5.5 0 0 1 .86.46l-1.92 6.02A1 1 0 0 0 13 10h7a1 1 0 0 1 .78 1.63l-9.9 10.2a.5.5 0 0 1-.86-.46l1.92-6.02A1 1 0 0 0 11 14z"/>',
    "waves": '<path d="M2 6c.6.5 1.2 1 2.5 1C7 7 7 5 9.5 5c2.6 0 2.4 2 5 2 2.5 0 2.5-2 5-2 1.3 0 1.9.5 2.5 1"/><path d="M2 12c.6.5 1.2 1 2.5 1 2.5 0 2.5-2 5-2 2.6 0 2.4 2 5 2 2.5 0 2.5-2 5-2 1.3 0 1.9.5 2.5 1"/><path d="M2 18c.6.5 1.2 1 2.5 1 2.5 0 2.5-2 5-2 2.6 0 2.4 2 5 2 2.5 0 2.5-2 5-2 1.3 0 1.9.5 2.5 1"/>',
    "test-tube": '<path d="M14.5 2v17.5c0 1.4-1.1 2.5-2.5 2.5c-1.4 0-2.5-1.1-2.5-2.5V2"/><path d="M8.5 2h7"/><path d="M14.5 16h-5"/>',
    "activity": '<path d="M22 12h-2.48a2 2 0 0 0-1.93 1.46l-2.35 8.36a.25.25 0 0 1-.48 0L9.24 2.18a.25.25 0 0 0-.48 0l-2.35 8.36A2 2 0 0 1 4.49 12H2"/>',
    "leaf": '<path d="M11 20A7 7 0 0 1 9.8 6.1C15.5 5 17 4.48 19 2c1 2 2 4.18 2 8 0 5.5-4.78 10-10 10Z"/><path d="M2 21c0-3 1.85-5.36 5.08-6C9.5 14.52 12 13 13 12"/>',
    "arrow-right": '<path d="M5 12h14"/><path d="m12 5 7 7-7 7"/>',
    "chevron-down": '<path d="m6 9 6 6 6-6"/>',
    "menu": '<path d="M4 6h16"/><path d="M4 12h16"/><path d="M4 18h16"/>',
    "x": '<path d="M18 6 6 18"/><path d="m6 6 12 12"/>',
    "phone": '<path d="M22 16.92v3a2 2 0 0 1-2.18 2 19.79 19.79 0 0 1-8.63-3.07 19.5 19.5 0 0 1-6-6 19.79 19.79 0 0 1-3.07-8.67A2 2 0 0 1 4.11 2h3a2 2 0 0 1 2 1.72c.13.96.36 1.9.7 2.81a2 2 0 0 1-.45 2.11L8.09 9.91a16 16 0 0 0 6 6l1.27-1.27a2 2 0 0 1 2.11-.45c.91.34 1.85.57 2.81.7A2 2 0 0 1 22 16.92z"/>',
    "mail": '<rect width="20" height="16" x="2" y="4" rx="2"/><path d="m22 7-8.97 5.7a1.94 1.94 0 0 1-2.06 0L2 7"/>',
    "map-pin": '<path d="M20 10c0 4.99-5.53 10.19-7.4 11.8a1 1 0 0 1-1.2 0C9.53 20.19 4 14.99 4 10a8 8 0 0 1 16 0"/><circle cx="12" cy="10" r="3"/>',
    "check": '<path d="M20 6 9 17l-5-5"/>',
    "award": '<circle cx="12" cy="8" r="6"/><path d="M15.48 12.89 17 22l-5-3-5 3 1.52-9.11"/>',
    "truck": '<path d="M14 18V6a2 2 0 0 0-2-2H4a2 2 0 0 0-2 2v11a1 1 0 0 0 1 1h2"/><path d="M15 18H9"/><path d="M19 18h2a1 1 0 0 0 1-1v-3.65a1 1 0 0 0-.22-.62l-3.48-4.35A1 1 0 0 0 17.52 8H14"/><circle cx="17" cy="18" r="2"/><circle cx="7" cy="18" r="2"/>',
    "users": '<path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M22 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/>',
    "graduation": '<path d="M21.42 10.92a1 1 0 0 0-.02-1.84L12.83 5.18a2 2 0 0 0-1.66 0L2.6 9.08a1 1 0 0 0 0 1.83l8.57 3.91a2 2 0 0 0 1.66 0z"/><path d="M22 10v6"/><path d="M6 12.5V16a6 3 0 0 0 12 0v-3.5"/>',
    "flask": '<path d="M10 2v7.31"/><path d="M14 9.3V1.99"/><path d="M8.5 2h7"/><path d="M14 9.3a6.5 6.5 0 1 1-4 0"/><path d="M5.52 16h12.96"/>',
    "globe": '<circle cx="12" cy="12" r="10"/><path d="M12 2a14.5 14.5 0 0 0 0 20 14.5 14.5 0 0 0 0-20"/><path d="M2 12h20"/>',
    "target": '<circle cx="12" cy="12" r="10"/><circle cx="12" cy="12" r="6"/><circle cx="12" cy="12" r="2"/>',
    "eye": '<path d="M2.06 12.35a1 1 0 0 1 0-.7 10.75 10.75 0 0 1 19.88 0 1 1 0 0 1 0 .7 10.75 10.75 0 0 1-19.88 0"/><circle cx="12" cy="12" r="3"/>',
    "flag": '<path d="M4 22V4a1 1 0 0 1 .4-.8A6 6 0 0 1 8 2c3 0 5 2 7.33 2q2 0 3.67-.8a1 1 0 0 1 1 .8v11a1 1 0 0 1-.4.8A6 6 0 0 1 16 16c-3 0-5-2-8-2a6 6 0 0 0-4 1.528"/>',
    "handshake": '<path d="m11 17 2 2a1 1 0 1 0 3-3"/><path d="m14 14 2.5 2.5a1 1 0 1 0 3-3l-3.88-3.88a3 3 0 0 0-4.24 0l-.88.88a1 1 0 1 1-3-3l2.81-2.81a5.79 5.79 0 0 1 7.06-.87l.47.28a2 2 0 0 0 1.42.25L21 4"/><path d="m21 3 1 11h-2"/><path d="M3 3 2 14l6.5 6.5a1 1 0 1 0 3-3"/><path d="M3 4h8"/>',
    "clipboard-check": '<rect width="8" height="4" x="8" y="2" rx="1"/><path d="M16 4h2a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2h2"/><path d="m9 14 2 2 4-4"/>',
    "facebook": '<path d="M18 2h-3a5 5 0 0 0-5 5v3H7v4h3v8h4v-8h3l1-4h-4V7a1 1 0 0 1 1-1h3z"/>',
    "linkedin": '<path d="M16 8a6 6 0 0 1 6 6v7h-4v-7a2 2 0 0 0-2-2 2 2 0 0 0-2 2v7h-4v-7a6 6 0 0 1 6-6z"/><rect width="4" height="12" x="2" y="9"/><circle cx="4" cy="4" r="2"/>',
    "instagram": '<rect width="20" height="20" x="2" y="2" rx="5"/><path d="M16 11.37A4 4 0 1 1 12.63 8 4 4 0 0 1 16 11.37z"/><path d="M17.5 6.5h.01"/>',
    "search": '<circle cx="11" cy="11" r="8"/><path d="m21 21-4.3-4.3"/>',
    "info": '<circle cx="12" cy="12" r="10"/><path d="M12 16v-4"/><path d="M12 8h.01"/>',
    "trending-up": '<path d="M22 7 13.5 15.5 8.5 10.5 2 17"/><path d="M16 7h6v6"/>',
    "building": '<rect width="16" height="20" x="4" y="2" rx="2"/><path d="M9 22v-4h6v4"/><path d="M8 6h.01"/><path d="M16 6h.01"/><path d="M12 6h.01"/><path d="M12 10h.01"/><path d="M12 14h.01"/><path d="M16 10h.01"/><path d="M16 14h.01"/><path d="M8 10h.01"/><path d="M8 14h.01"/>',
    "briefcase": '<path d="M16 20V4a2 2 0 0 0-2-2h-4a2 2 0 0 0-2 2v16"/><rect width="20" height="14" x="2" y="6" rx="2"/>',
    "megaphone": '<path d="m3 11 18-5v12L3 14v-3z"/><path d="M11.6 16.8a3 3 0 1 1-5.8-1.6"/>',
    "factory": '<path d="M2 20a2 2 0 0 0 2 2h16a2 2 0 0 0 2-2V8l-7 5V8l-7 5V4a2 2 0 0 0-2-2H4a2 2 0 0 0-2 2Z"/>',
    "calculator": '<rect width="16" height="20" x="4" y="2" rx="2"/><path d="M8 6h8"/><path d="M16 14v4"/><path d="M8 10h.01"/><path d="M12 10h.01"/><path d="M16 10h.01"/><path d="M8 14h.01"/><path d="M12 14h.01"/><path d="M8 18h.01"/><path d="M12 18h.01"/>',
    "scale": '<path d="m16 16 3-8 3 8c-.87.65-1.92 1-3 1s-2.13-.35-3-1Z"/><path d="m2 16 3-8 3 8c-.87.65-1.92 1-3 1s-2.13-.35-3-1Z"/><path d="M7 21h10"/><path d="M12 3v18"/><path d="M3 7h2c2 0 5-1 7-2 2 1 5 2 7 2h2"/>',
    "lightbulb": '<path d="M15 14c.2-1 .7-1.7 1.5-2.5 1-.9 1.5-2.2 1.5-3.5A6 6 0 0 0 6 8c0 1 .2 2.2 1.5 3.5.7.7 1.3 1.5 1.5 2.5"/><path d="M9 18h6"/><path d="M10 22h4"/>',
    "rocket": '<path d="M4.5 16.5c-1.5 1.26-2 5-2 5s3.74-.5 5-2c.71-.84.7-2.13-.09-2.91a2.18 2.18 0 0 0-2.91-.09z"/><path d="m12 15-3-3a22 22 0 0 1 2-3.95A12.88 12.88 0 0 1 22 2c0 2.72-.78 7.5-6 11a22.35 22.35 0 0 1-4 2z"/><path d="M9 12H4s.55-3.03 2-4c1.62-1.08 5 0 5 0"/><path d="M12 15v5s3.03-.55 4-2c1.08-1.62 0-5 0-5"/>',
    "warehouse": '<path d="M22 8.35V20a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2V8.35A2 2 0 0 1 3.26 6.5l8-3.2a2 2 0 0 1 1.48 0l8 3.2A2 2 0 0 1 22 8.35Z"/><path d="M6 18h12"/><path d="M6 14h12"/><rect width="12" height="12" x="6" y="10"/>',
    "file-check": '<path d="M15 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V7Z"/><path d="M14 2v4a2 2 0 0 0 2 2h4"/><path d="m9 15 2 2 4-4"/>',
    "clock": '<circle cx="12" cy="12" r="10"/><path d="M12 6v6l4 2"/>',
    "calendar": '<path d="M8 2v4"/><path d="M16 2v4"/><rect width="18" height="18" x="3" y="4" rx="2"/><path d="M3 10h18"/>',
    "heart": '<path d="M19 14c1.49-1.46 3-3.21 3-5.5A5.5 5.5 0 0 0 16.5 3c-1.76 0-3 .5-4.5 2-1.5-1.5-2.74-2-4.5-2A5.5 5.5 0 0 0 2 8.5c0 2.3 1.5 4.05 3 5.5l7 7Z"/>',
    "send": '<path d="M14.536 21.686a.5.5 0 0 0 .937-.024l6.5-19a.496.496 0 0 0-.635-.635l-19 6.5a.5.5 0 0 0-.024.937l7.93 3.18a2 2 0 0 1 1.112 1.11z"/><path d="m21.854 2.147-10.94 10.939"/>',
    "home": '<path d="M15 21v-8a1 1 0 0 0-1-1h-4a1 1 0 0 0-1 1v8"/><path d="M3 10a2 2 0 0 1 .709-1.528l7-5.999a2 2 0 0 1 2.582 0l7 5.999A2 2 0 0 1 21 10v9a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/>',
    "camera": '<path d="M14.5 4h-5L7 7H4a2 2 0 0 0-2 2v9a2 2 0 0 0 2 2h16a2 2 0 0 0 2-2V9a2 2 0 0 0-2-2h-3l-2.5-3z"/><circle cx="12" cy="13" r="3"/>',
    "chevron-right": '<path d="m9 18 6-6-6-6"/>',
}

# ---------- media page data (fictional) ----------
EVENTS = [
    ("cme-transplant", "12 Oct 2025", "Transplant Care CME, Lahore", "A half-day update for nephrologists on immunosuppression and long-term graft care.", "#1D4ED8", "graduation"),
    ("conference-2025", "8 Jun 2025", "Annual National Sales Conference", "Our field teams gathered to recognise top performers and plan the year ahead.", "#0E7490", "award"),
    ("icu-symposium", "22 Mar 2025", "Critical Care Symposium, Karachi", "Intensivists discussed antimicrobial stewardship and resistant infections.", "#B91C1C", "activity"),
    ("health-camp", "14 Nov 2024", "World Diabetes Day Health Camp", "Free screenings and awareness sessions for the community, run with local volunteers.", "#15803D", "heart"),
    ("launch-event", "5 Sep 2024", "New Antiemetic Launch Meeting", "Oncologists and pharmacists joined the launch of our latest antiemetic.", "#0369A1", "rocket"),
    ("training-week", "18 Feb 2024", "Managers' Quarterly Training", "Leadership, coaching and scientific selling workshops for regional managers.", "#6D28D9", "users"),
]
GALLERY = [
    ("Annual sales conference", "2025", "#0E7490", "award", True),
    ("Transplant care CME", "2025", "#1D4ED8", "graduation", False),
    ("Community health camp", "2024", "#15803D", "heart", False),
    ("Quality audit at a partner warehouse", "2024", "#0F766E", "clipboard-check", False),
    ("Critical care symposium", "2025", "#B91C1C", "activity", False),
    ("Product launch meeting", "2024", "#0369A1", "rocket", True),
    ("Head office team", "2025", "#155E75", "users", False),
    ("Hospital product presentation", "2024", "#6D28D9", "megaphone", False),
    ("Distribution partners meet", "2023", "#B45309", "truck", False),
    ("Internship graduation", "2024", "#BE185D", "graduation", False),
]


def scene_svg(color, icon_name, seed, w=800, h=600):
    """Decorative illustration used where real photos will later go."""
    import random
    rnd = random.Random(seed)
    light, dark = shade(color, 1.5), shade(color, 0.6)
    circles = "".join(
        f'<circle cx="{rnd.randint(0, w)}" cy="{rnd.randint(0, h)}" r="{rnd.randint(30, 160)}" fill="#fff" fill-opacity="{rnd.choice([.05, .07, .1])}"/>'
        for _ in range(7))
    dots = "".join(f'<circle cx="{x}" cy="{y}" r="2.2" fill="#fff" fill-opacity=".25"/>'
                   for x in range(40, w, 40) for y in range(40, h, 40) if (x * 7 + y * 3 + seed) % 5 == 0)
    s = min(w, h) * .32
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img" aria-hidden="true">
<defs><linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{light}"/><stop offset=".55" stop-color="{color}"/><stop offset="1" stop-color="{dark}"/></linearGradient></defs>
<rect width="{w}" height="{h}" fill="url(#bg)"/>{dots}{circles}
<circle cx="{w / 2}" cy="{h / 2}" r="{s * .95:.0f}" fill="#fff" fill-opacity=".14"/>
<circle cx="{w / 2}" cy="{h / 2}" r="{s * .7:.0f}" fill="#fff" fill-opacity=".18"/>
<g transform="translate({w / 2 - s / 2:.1f} {h / 2 - s / 2:.1f}) scale({s / 24:.3f})" fill="none" stroke="#fff" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round">{ICONS[icon_name]}</g>
</svg>
'''


def events_html(root):
    out = []
    for slug, dt, title, text, col, ic in EVENTS:
        out.append(f'''<article class="event reveal">
  <img src="{root}assets/img/media/event-{slug}.svg" alt="" width="800" height="500" loading="lazy">
  <div class="event__body"><span class="event__date">{icon('calendar')} {dt}</span><h3>{esc(title)}</h3><p>{esc(text)}</p></div>
</article>''')
    return "\n".join(out)


def gallery_html(root):
    out = []
    for i, (title, yr, col, ic, wide) in enumerate(GALLERY):
        out.append(f'''<button type="button" class="gallery__item{' gallery__item--wide' if wide else ''}" data-full="{root}assets/img/media/gallery-{i + 1}.svg" data-title="{esc(title)}" data-meta="{yr} · illustration placeholder">
  <img src="{root}assets/img/media/gallery-{i + 1}.svg" alt="{esc(title)} (illustration)" width="800" height="600" loading="lazy">
  <span class="gallery__cap">{esc(title)}</span>
</button>''')
    return "\n".join(out)

# ---------- sample data for company pages (fictional) ----------
GROWTH = [  # (year, net sales in PKR million) — SAMPLE DATA
    (2005, 120), (2006, 150), (2007, 185), (2008, 230), (2009, 270), (2010, 300), (2011, 340),
    (2012, 375), (2013, 410), (2014, 465), (2015, 500), (2016, 550), (2017, 590), (2018, 640),
    (2019, 700), (2020, 745), (2021, 810), (2022, 870), (2023, 925), (2024, 990), (2025, 1060),
]

# Region colours: validated categorical slots (dataviz validator, light surface).
REGIONS = {"north": ("North", "#2a78d6"), "central": ("Central", "#eb6834"), "south": ("South", "#1baf7a")}
# (city, lat, lon, region, is_office)
CITIES = [
    ("Gilgit", 35.92, 74.31, "north", False), ("Chitral", 35.85, 71.79, "north", False),
    ("Mingora", 34.77, 72.36, "north", False), ("Muzaffarabad", 34.37, 73.47, "north", False),
    ("Abbottabad", 34.15, 73.21, "north", False), ("Mardan", 34.20, 72.04, "north", False),
    ("Peshawar", 34.01, 71.58, "north", False), ("Islamabad", 33.68, 73.05, "north", True),
    ("D.I. Khan", 31.83, 70.90, "north", False),
    ("Sialkot", 32.49, 74.53, "central", False), ("Gujranwala", 32.16, 74.19, "central", False),
    ("Sargodha", 32.08, 72.67, "central", False), ("Lahore", 31.55, 74.34, "central", True),
    ("Faisalabad", 31.42, 73.08, "central", False), ("Sahiwal", 30.66, 73.10, "central", False),
    ("Multan", 30.16, 71.52, "central", False), ("Bahawalpur", 29.40, 71.68, "central", False),
    ("Rahim Yar Khan", 28.42, 70.30, "central", False),
    ("Zhob", 31.34, 69.45, "south", False), ("Quetta", 30.18, 67.00, "south", False),
    ("Khuzdar", 27.80, 66.61, "south", False), ("Sukkur", 27.70, 68.86, "south", False),
    ("Larkana", 27.56, 68.21, "south", False), ("Nawabshah", 26.24, 68.41, "south", False),
    ("Turbat", 26.00, 63.04, "south", False), ("Gwadar", 25.12, 62.33, "south", False),
    ("Hyderabad", 25.40, 68.37, "south", False), ("Mirpur Khas", 25.53, 69.01, "south", False),
    ("Karachi", 24.86, 67.00, "south", True),
]


def growth_chart():
    top = 1200
    plot = []
    for i, (yr, val) in enumerate(GROWTH):
        last = " bar--last" if i == len(GROWTH) - 1 else ""
        plot.append(
            f'<button type="button" class="bar{last}" style="--h:{val / top * 100:.1f}%" '
            f'aria-label="{yr}: PKR {val:,} million">'
            f'<span class="bar__fill"></span><span class="bar__tip" role="tooltip"><strong>{yr}</strong>PKR {val:,} million</span></button>')
    axis = "".join(f'<span style="bottom:{v / top * 100:.0f}%">{v:,}</span>' for v in (0, 300, 600, 900, 1200))
    xs = "".join(f"<span>'{str(yr)[2:]}</span>" for yr, _ in GROWTH)
    rows = "".join(
        f"<tr><td>{yr}</td><td class=\"num\">{val:,}</td><td class=\"num\">{'—' if i == 0 else f'{(val / GROWTH[i - 1][1] - 1) * 100:+.1f}%'}</td></tr>"
        for i, (yr, val) in enumerate(GROWTH))
    return f'''<div class="bars reveal">
  <div class="bars__axis" aria-hidden="true">{axis}</div>
  <div class="bars__plot" role="group" aria-label="Net sales by year, 2005 to 2025, PKR million">{''.join(plot)}</div>
  <div class="bars__x" aria-hidden="true">{xs}</div>
</div>
<details class="table-toggle">
  <summary>View as a table</summary>
  <div class="table-wrap"><table class="data-table"><thead><tr><th>Year</th><th class="num">Net sales (PKR million)</th><th class="num">Growth vs prior year</th></tr></thead><tbody>{rows}</tbody></table></div>
</details>'''


# Nationwide distribution map: head office in Lahore connected to major cities in every province.
NETWORK = [  # (city, lat, lon, label?)
    ("Lahore", 31.55, 74.34, True), ("Islamabad", 33.68, 73.05, True), ("Rawalpindi", 33.60, 73.04, False),
    ("Peshawar", 34.01, 71.58, True), ("Mardan", 34.20, 72.04, False), ("Abbottabad", 34.15, 73.21, False),
    ("Swat", 34.77, 72.36, False), ("D.I. Khan", 31.83, 70.90, False),
    ("Sialkot", 32.49, 74.53, False), ("Gujranwala", 32.16, 74.19, False), ("Sargodha", 32.08, 72.67, False),
    ("Faisalabad", 31.42, 73.08, False), ("Sahiwal", 30.66, 73.10, False), ("Multan", 30.16, 71.52, True),
    ("Bahawalpur", 29.40, 71.68, False), ("Rahim Yar Khan", 28.42, 70.30, False), ("D.G. Khan", 30.05, 70.64, False),
    ("Sukkur", 27.70, 68.86, True), ("Larkana", 27.56, 68.21, False), ("Nawabshah", 26.24, 68.41, False),
    ("Hyderabad", 25.40, 68.37, True), ("Karachi", 24.86, 67.00, True),
    ("Quetta", 30.18, 67.00, True), ("Khuzdar", 27.80, 66.61, False),
]
PROVINCES = [("PUNJAB", 29.2, 73.3), ("SINDH", 26.6, 70.3), ("KHYBER PAKHTUNKHWA", 35.0, 71.6), ("BALOCHISTAN", 28.9, 66.4)]


def network_map(uid="m"):
    lon0, lon1, lat0, lat1 = 64.6, 75.6, 24.2, 35.4
    w, h = 560, 560

    def xy(lat, lon):
        return (30 + (lon - lon0) / (lon1 - lon0) * (w - 60), 24 + (lat1 - lat) / (lat1 - lat0) * (h - 48))
    hx, hy = xy(31.55, 74.34)
    parts = [f'<defs><radialGradient id="{uid}-glow"><stop offset="0" stop-color="#22D3EE" stop-opacity=".35"/>'
             f'<stop offset="1" stop-color="#22D3EE" stop-opacity="0"/></radialGradient></defs>']
    for name, lat, lon in PROVINCES:
        x, y = xy(lat, lon)
        parts.append(f'<text class="map-region" x="{x:.0f}" y="{y:.0f}" text-anchor="middle">{name}</text>')
    for i, (name, lat, lon, _) in enumerate(NETWORK):
        if name == "Lahore":
            continue
        x, y = xy(lat, lon)
        mx, my = (hx + x) / 2, (hy + y) / 2
        dx, dy = x - hx, y - hy
        cx, cy = mx - dy * .18, my + dx * .18  # gentle curve
        parts.append(f'<path class="map-link" style="--d:{i * 0.06:.2f}s" d="M{hx:.1f} {hy:.1f} Q{cx:.1f} {cy:.1f} {x:.1f} {y:.1f}" pathLength="1"/>')
    for name, lat, lon, label in NETWORK:
        x, y = xy(lat, lon)
        if name == "Lahore":
            continue
        parts.append(f'<circle class="map-city" cx="{x:.1f}" cy="{y:.1f}" r="{5.5 if label else 4}"><title>{name}</title></circle>')
        if label:
            anchor, dx = ("start", 10) if name in ("Hyderabad", "Sukkur", "Multan", "Islamabad") else ("end", -10)
            parts.append(f'<text class="map-label" x="{x + dx:.1f}" y="{y + 4:.1f}" text-anchor="{anchor}">{name}</text>')
    parts.append(f'<circle cx="{hx:.1f}" cy="{hy:.1f}" r="34" fill="url(#{uid}-glow)"/>'
                 f'<circle class="map-pulse" cx="{hx:.1f}" cy="{hy:.1f}" r="10"/>'
                 f'<circle cx="{hx:.1f}" cy="{hy:.1f}" r="9" fill="#163F5E" stroke="#fff" stroke-width="3"><title>Lahore head office</title></circle>'
                 f'<text class="map-hq" x="{hx + 14:.1f}" y="{hy + 5:.1f}">Lahore</text>'
                 f'<text class="map-hq-sub" x="{hx + 14:.1f}" y="{hy + 20:.1f}">Head Office</text>')
    return (f'<svg class="network-map" viewBox="0 0 {w} {h}" role="img" aria-labelledby="{uid}-title">'
            f'<title id="{uid}-title">Nationwide distribution network: Lahore head office connected to major cities across Punjab, '
            f'Sindh, Khyber Pakhtunkhwa and Balochistan</title>{"".join(parts)}</svg>'
            f'<ul class="legend"><li><i class="hub"></i>Head office, Lahore</li><li><i style="background:#0891B2"></i>Cities served</li></ul>')


def coverage_map():
    lon0, lon1, lat0, lat1 = 60.8, 76.2, 23.6, 37.0
    w, h = 520, 470
    def xy(lat, lon):
        return (24 + (lon - lon0) / (lon1 - lon0) * (w - 48), 20 + (lat1 - lat) / (lat1 - lat0) * (h - 40))
    hubs = {c[0]: xy(c[1], c[2]) for c in CITIES if c[4]}
    parts = []

    def hull(pts):
        pts = sorted(set(pts))
        if len(pts) < 3:
            return pts
        def cross(o, a, b):
            return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
        lower, upper = [], []
        for p in pts:
            while len(lower) >= 2 and cross(lower[-2], lower[-1], p) <= 0:
                lower.pop()
            lower.append(p)
        for p in reversed(pts):
            while len(upper) >= 2 and cross(upper[-2], upper[-1], p) <= 0:
                upper.pop()
            upper.append(p)
        return lower[:-1] + upper[:-1]

    # soft region "territories" so the dots read as areas, not a scatter
    for reg, (_, col) in REGIONS.items():
        pts = hull([xy(c[1], c[2]) for c in CITIES if c[3] == reg])
        d = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts) + " Z"
        parts.append(f'<path d="{d}" fill="{col}" fill-opacity=".09" stroke="{col}" stroke-opacity=".09" '
                     f'stroke-width="40" stroke-linejoin="round"/>')
    # faint links from each city to its regional office
    office_of = {"north": "Islamabad", "central": "Lahore", "south": "Karachi"}
    for name, lat, lon, reg, office in CITIES:
        if office:
            continue
        x, y = xy(lat, lon)
        hx, hy = hubs[office_of[reg]]
        parts.append(f'<line x1="{hx:.1f}" y1="{hy:.1f}" x2="{x:.1f}" y2="{y:.1f}" stroke="{REGIONS[reg][1]}" stroke-opacity=".28" stroke-width="1.5"/>')
    for name, lat, lon, reg, office in CITIES:
        x, y = xy(lat, lon)
        col = REGIONS[reg][1]
        if office:
            parts.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="16" fill="{col}" fill-opacity=".18"/>'
                         f'<circle cx="{x:.1f}" cy="{y:.1f}" r="8" fill="#fff" stroke="#0B2F2D" stroke-width="3"><title>{name} office</title></circle>'
                         f'<text class="map-hub-label" x="{x + 14:.1f}" y="{y + 4:.1f}">{name}</text>')
        else:
            parts.append(f'<circle class="map-dot" cx="{x:.1f}" cy="{y:.1f}" r="6" fill="{col}" stroke="#F2FDFC" stroke-width="2"><title>{name} ({REGIONS[reg][0]})</title></circle>')
    legend = "".join(f'<li><i style="background:{c}"></i>{n} region</li>' for n, c in REGIONS.values())
    return (f'<svg viewBox="0 0 {w} {h}" role="img" aria-labelledby="map-title"><title id="map-title">Map of cities served by '
            f'region (sample coverage): north, central and south, with offices in Islamabad, Lahore and Karachi</title>{"".join(parts)}</svg>'
            f'<ul class="legend">{legend}<li><i class="hub"></i>Office</li></ul>')


def icon(name, cls="icon"):
    body = ICONS.get(name)
    if body is None:
        raise KeyError(f"Unknown icon: {name}")
    return (f'<svg class="{cls}" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
            f'stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{body}</svg>')


def esc(s):
    return html.escape(str(s), quote=True)


def shade(hex_color, factor):
    """factor <1 darkens, >1 lightens (towards white)."""
    h = hex_color.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    if factor < 1:
        r, g, b = (int(c * factor) for c in (r, g, b))
    else:
        t = factor - 1
        r, g, b = (int(c + (255 - c) * t) for c in (r, g, b))
    return f"#{r:02x}{g:02x}{b:02x}"


def pack_svg(p, cat):
    """A 2.5D medicine box drawn in SVG, coloured by therapeutic area."""
    c = cat["color"]
    light, dark, pale = shade(c, 1.55), shade(c, 0.7), shade(c, 1.88)
    name = esc(p["name"].replace(" Injection", "").replace(" Tablet", ""))
    generic = p["generic"]
    if len(generic) > 30:
        generic = generic[:28].rstrip(" +") + "…"
    generic = esc(generic)
    strength = esc(" | ".join(p["strengths"][:3]))
    form = esc(p["form"].split("(")[0].strip())
    if len(form) > 34:
        form = form[:32] + "…"
    badge = "Rx only" if p["rx"] else "Supplement"
    font = "'Segoe UI', Arial, Helvetica, sans-serif"
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 300" role="img" aria-label="{name} pack (illustration)">
  <defs>
    <linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{c}"/><stop offset="1" stop-color="{dark}"/></linearGradient>
    <radialGradient id="sh" cx="0.5" cy="0.5" r="0.5"><stop offset="0" stop-color="#0b3b46" stop-opacity=".28"/><stop offset="1" stop-color="#0b3b46" stop-opacity="0"/></radialGradient>
  </defs>
  <ellipse cx="200" cy="262" rx="175" ry="18" fill="url(#sh)"/>
  <polygon points="40,82 300,82 352,48 92,48" fill="{light}"/>
  <polygon points="300,82 352,48 352,214 300,250" fill="{dark}"/>
  <rect x="40" y="82" width="260" height="168" fill="#ffffff"/>
  <rect x="40" y="82" width="260" height="168" fill="{pale}" opacity=".35"/>
  <path d="M40 206 L300 176 L300 250 L40 250 Z" fill="url(#g)"/>
  <path d="M40 222 L300 192" stroke="#ffffff" stroke-opacity=".35" stroke-width="2"/>
  <rect x="40" y="82" width="10" height="124" fill="{c}"/>
  <g transform="translate(64 100)">
    <rect width="20" height="20" rx="6" fill="url(#g)"/>
    <path d="M6 14 L14 6" stroke="#fff" stroke-width="3" stroke-linecap="round"/>
    <text x="27" y="15" font-family="{font}" font-size="11" font-weight="700" fill="#134E4A" letter-spacing=".5">BIOMERCK</text>
  </g>
  <text x="64" y="150" font-family="{font}" font-size="30" font-weight="800" fill="{dark}">{name}</text>
  <text x="64" y="171" font-family="{font}" font-size="13" fill="#134E4A">{generic}</text>
  <text x="64" y="189" font-family="{font}" font-size="11" fill="#406763">{form}</text>
  <text x="62" y="238" font-family="{font}" font-size="15" font-weight="700" fill="#ffffff">{strength}</text>
  <rect x="226" y="98" width="60" height="20" rx="10" fill="none" stroke="{c}" stroke-width="1.5"/>
  <text x="256" y="112" text-anchor="middle" font-family="{font}" font-size="10" font-weight="700" fill="{dark}">{badge}</text>
</svg>
'''


def load_data():
    data = json.loads((SRC / "data" / "products.json").read_text(encoding="utf-8-sig"))
    cats = {c["id"]: c for c in data["categories"]}
    for p in data["products"]:
        assert p["category"] in cats, p["slug"]
    return data, cats


def product_card(p, cats, root):
    cat = cats[p["category"]]
    return f'''<article class="product-card reveal">
  <a class="product-card__media" href="{root}products/{p['slug']}.html" tabindex="-1" aria-hidden="true" style="--tint:{cat['color']}">
    <img src="{root}assets/img/products/{p['slug']}.jpg" alt="" width="1200" height="900" loading="lazy">
  </a>
  <div class="product-card__body">
    <span class="chip" style="--chip:{cat['color']}">{esc(cat.get('short', cat['name']))}</span>
    <h3 class="product-card__title"><a href="{root}products/{p['slug']}.html">{esc(p['name'])}</a></h3>
    <p class="product-card__generic">{esc(p['generic'])}</p>
    <p class="product-card__meta">{esc(p['form'])} · {esc(', '.join(p['strengths']))}</p>
  </div>
</article>'''


def form_group(p):
    f = p["form"].lower()
    if any(k in f for k in ("inject", "infusion", "concentrate")):
        return "injectable"
    if "inhal" in f:
        return "other"
    return "oral"


FORM_LABEL = {"injectable": "Injectable", "oral": "Oral", "other": "Inhalation"}


def catalogue_card(p, cats, root):
    cat = cats[p["category"]]
    search = " ".join([p["name"], p["generic"], cat["name"], cat.get("division", ""), p["form"], p.get("tagline", ""), " ".join(p.get("indications", []))]).lower()
    rx = "Rx" if p["rx"] else "OTC supplement"
    return f'''<article class="product-card" data-category="{p['category']}" data-form="{form_group(p)}" data-search="{esc(search)}">
  <a class="product-card__media" href="{root}products/{p['slug']}.html" tabindex="-1" aria-hidden="true" style="--tint:{cat['color']}">
    <img src="{root}assets/img/products/{p['slug']}.jpg" alt="" width="1200" height="900" loading="lazy">
  </a>
  <div class="product-card__body">
    <span class="chip" style="--chip:{cat['color']}">{esc(cat.get('short', cat['name']))}</span>
    <h3 class="product-card__title"><a href="{root}products/{p['slug']}.html">{esc(p['name'])}</a></h3>
    <p class="product-card__generic">{esc(p['generic'])}</p>
    <p class="product-card__meta">{esc(p['form'])} · {esc(', '.join(p['strengths']))}</p>
    <p class="product-card__tags"><span>{FORM_LABEL[form_group(p)]}</span><span>{rx}</span></p>
  </div>
</article>'''


def category_filters(categories, counts, total):
    btns = [f'<button type="button" class="filter-chip" data-filter="all" aria-pressed="true">All <span>{total}</span></button>']
    for c in categories:
        btns.append(f'<button type="button" class="filter-chip" data-filter="{c["id"]}" aria-pressed="false" style="--chip:{c["color"]}">'
                    f'{esc(c.get("short", c["name"]))} <span>{counts[c["id"]]}</span></button>')
    return "\n".join(btns)


def administration_note(p):
    g = form_group(p)
    f = p["form"].lower()
    if g == "injectable":
        if "powder" in f or "lyophil" in f:
            return "For use by healthcare professionals. Reconstitute with a suitable diluent as directed in the approved prescribing information, then give by the stated route."
        return "For use by healthcare professionals. Dilute where required and give by the stated route according to the approved prescribing information."
    if g == "other":
        return "For use only by trained anesthesia professionals with a calibrated vaporiser and appropriate monitoring."
    if "sachet" in f:
        return "Dissolve the contents of one sachet in a glass of water and drink straight away, or as advised by a healthcare professional."
    if "capsule" in f:
        return "Swallow whole with water. Take at the same times each day; do not open or crush unless advised."
    return "Swallow whole with a glass of water, with or without food unless advised otherwise."


def product_page(p, cat, products, cats):
    root = "../"
    color = cat["color"]
    related = [q for q in products if q["category"] == p["category"] and q["slug"] != p["slug"]]
    if len(related) < 3:
        related += [q for q in products if q["category"] != p["category"] and q.get("featured") and q["slug"] != p["slug"]]
    related = related[:3]
    idx = products.index(p)
    prev_p, next_p = products[idx - 1], products[(idx + 1) % len(products)]
    # Only factual details from the packs and the client's division text are shown.
    # Optional fields (indications, storage) appear only if the client supplies them in products.json.
    strengths = "".join(f'<li><span class="strength">{esc(s)}</span></li>' for s in p["strengths"])
    status = "Prescription medicine" if p["rx"] else "Wellness / nutraceutical product"
    facts = (f'<div><dt>Brand</dt><dd>{esc(p["name"])}</dd></div>'
             f'<div><dt>Active ingredient(s)</dt><dd>{esc(p["generic"])}</dd></div>'
             f'<div><dt>Dosage form</dt><dd>{esc(p["form"])}</dd></div>'
             f'<div><dt>Strengths / packs</dt><dd><ul class="strengths">{strengths}</ul></dd></div>'
             f'<div><dt>Division</dt><dd>{esc(cat.get("division", cat["name"]))}</dd></div>'
             f'<div><dt>Type</dt><dd>{status}</dd></div>')
    extra = ""
    if p.get("indications"):
        tick = icon("check")
        items = "".join(f"<li>{tick}<span>{esc(x)}</span></li>" for x in p["indications"])
        extra += f'<h3>Indications</h3><ul class="ind-list">{items}</ul>'
    if p.get("storage"):
        extra += f'<h3>Storage</h3><p>{esc(p["storage"])}</p>'
    related_html = "\n".join(product_card(q, cats, root) for q in related)
    site = load_site()
    enquiry_links = ""
    if site.get("phone"):
        enquiry_links += f'<a href="tel:{tel(site)}">{icon("phone", "icon icon--sm")} {esc(site["phone"])}</a>'
    if site.get("email"):
        enquiry_links += f'<a href="mailto:{esc(site["email"])}">{icon("mail", "icon icon--sm")} {esc(site["email"])}</a>'
    if not enquiry_links:
        enquiry_links = f'<a href="{root}contact.html">{icon("mail", "icon icon--sm")} Contact us</a>'
    return f'''<section class="page-hero page-hero--product">
  <div class="container">
    <ol class="breadcrumb"><li><a href="{root}index.html">Home</a></li><li><a href="{root}products.html">Products</a></li><li><a href="{root}products.html?category={cat['id']}">{esc(cat.get('short', cat['name']))}</a></li><li aria-current="page">{esc(p['name'])}</li></ol>
    <div class="pd">
      <div class="pd__media" style="--tint:{color}">
        <img src="{root}assets/img/products/{p['slug']}.jpg" alt="{esc(p['name'])} packs" width="1200" height="900">
      </div>
      <div class="pd__info">
        <span class="chip" style="--chip:{color}">{icon(cat['icon'], 'icon icon--sm')} {esc(cat.get('division', cat['name']))}</span>
        <h1 class="pd__title">{esc(p['name'])}</h1>
        <p class="pd__generic">{esc(p['generic'])}</p>
        <p class="pd__summary">{esc(cat.get('desc', ''))}</p>
        <ul class="pd__meta">
          <li>{icon('pill', 'icon icon--sm')} {esc(p['form'])}</li>
          <li>{icon('flask', 'icon icon--sm')} {esc(' · '.join(p['strengths']))}</li>
          <li>{icon('file-check', 'icon icon--sm')} {status}</li>
        </ul>
        <div class="hero__actions">
          <a class="btn btn--cta" href="{root}contact.html">Contact us {icon('arrow-right')}</a>
          <a class="btn btn--ghost" href="{root}products.html?category={cat['id']}">More in {esc(cat.get('short', cat['name']))}</a>
        </div>
      </div>
    </div>
  </div>
</section>

<section class="section section--tight">
  <div class="container pd-body">
    <div>
      <h2>Product details</h2>
      <dl class="facts">{facts}</dl>
      {extra}
    </div>
    <aside class="pd-aside">
      <div class="disclaimer">{icon('info')}<div><strong>For healthcare professionals</strong><p>For full prescribing information, please contact Biomerck Pharma. Always follow the advice of a qualified doctor or pharmacist.</p></div></div>
      <div class="pd-contact">
        <strong>Product enquiries</strong>
        {enquiry_links}
      </div>
    </aside>
  </div>
</section>

<section class="section section--soft">
  <div class="container">
    <div class="section-head section-head--row">
      <div><p class="eyebrow">Related products</p><h2>You may also be looking for</h2></div>
      <a class="btn btn--ghost" href="{root}products.html">All products {icon('arrow-right')}</a>
    </div>
    <div class="product-grid">{related_html}</div>
    <nav class="pd-pager" aria-label="Browse products">
      <a href="{root}products/{prev_p['slug']}.html"><span>Previous</span><strong>{esc(prev_p['name'])}</strong></a>
      <a href="{root}products/{next_p['slug']}.html"><span>Next</span><strong>{esc(next_p['name'])}</strong></a>
    </nav>
  </div>
</section>'''


def load_site():
    p = SRC / "data" / "site.json"
    return json.loads(p.read_text(encoding="utf-8-sig")) if p.exists() else {}


def socials_html(s, cls="socials"):
    links = []
    if s.get("linkedin"):
        links.append(f'<a href="{esc(s["linkedin"])}" target="_blank" rel="noopener" aria-label="Biomerck Pharma on LinkedIn">{icon("linkedin")}</a>')
    if s.get("facebook"):
        links.append(f'<a href="{esc(s["facebook"])}" target="_blank" rel="noopener" aria-label="Biomerck Pharma on Facebook">{icon("facebook")}</a>')
    return f'<div class="{cls}">{"".join(links)}</div>' if links else ""


def tel(s):
    return s.get("phone_link") or "+" + "".join(ch for ch in s.get("phone", "") if ch.isdigit())


def contact_parts(s):
    """Top bar, footer column and contact-page cards, built only from details that exist in site.json."""
    phone, email, addr = s.get("phone"), s.get("email"), s.get("address")
    left = []
    if phone:
        left.append(f'<a href="tel:{tel(s)}">{icon("phone")}<span>{esc(phone)}</span></a>')
    if email:
        left.append(f'<a href="mailto:{esc(email)}">{icon("mail")}<span>{esc(email)}</span></a>')
    soc = socials_html(s, "topbar__social")
    topbar = ""
    if left or soc:
        topbar = (f'<div class="topbar"><div class="container"><div class="topbar__contact">{"".join(left)}</div>'
                  f'<div class="topbar__right"><span class="topbar__note">Your Health Is Our Concern</span>{soc}</div></div></div>')
    items = []
    map_open = f'<a href="{esc(s["map_link"])}" target="_blank" rel="noopener">' if s.get("map_link") else ""
    map_close = "</a>" if map_open else ""
    if addr:
        items.append(f'<li>{icon("map-pin")}<span>{map_open}{esc(addr)}{map_close}</span></li>')
    if phone:
        items.append(f'<li>{icon("phone")}<a href="tel:{tel(s)}">{esc(phone)}</a></li>')
    if email:
        items.append(f'<li>{icon("mail")}<a href="mailto:{esc(email)}">{esc(email)}</a></li>')
    footer = ""
    if items or socials_html(s):
        footer = (f'<div><h2 class="footer-title">Get in touch</h2><ul class="footer-contact">{"".join(items)}</ul>'
                  f'{socials_html(s)}</div>')
    cards = []

    def card(ic, title, body, extra=""):
        return (f'<div class="contact-card reveal"><span class="contact-card__icon">{icon(ic)}</span>'
                f'<h2 class="contact-card__title">{title}</h2>{body}{extra}</div>')
    if addr:
        cards.append(card("map-pin", "Head Office", f'<p class="contact-card__value">{esc(addr)}</p>',
                          f'<a class="btn btn--sm" href="{esc(s["map_link"])}" target="_blank" rel="noopener">Get directions {icon("arrow-right")}</a>' if s.get("map_link") else ""))
    if phone:
        cards.append(card("phone", "Phone", f'<p class="contact-card__value"><a href="tel:{tel(s)}">{esc(phone)}</a></p>',
                          f'<a class="btn btn--sm btn--ghost" href="tel:{tel(s)}">Call us {icon("arrow-right")}</a>'))
    if email:
        cards.append(card("mail", "Email", f'<p class="contact-card__value"><a href="mailto:{esc(email)}">{esc(email)}</a></p>',
                          f'<a class="btn btn--sm btn--ghost" href="mailto:{esc(email)}">Send an email {icon("arrow-right")}</a>'))
    if socials_html(s):
        links = []
        if s.get("linkedin"):
            links.append(f'<a class="social-pill" href="{esc(s["linkedin"])}" target="_blank" rel="noopener">{icon("linkedin")} LinkedIn</a>')
        if s.get("facebook"):
            links.append(f'<a class="social-pill" href="{esc(s["facebook"])}" target="_blank" rel="noopener">{icon("facebook")} Facebook</a>')
        cards.append(card("users", "Follow us", f'<div class="social-pills">{"".join(links)}</div>'))
    info = f'<div class="contact-cards">{"".join(cards)}</div>' if cards else ""
    return topbar, footer, info


PARTNER_COLORS = ["#0E7490", "#2F64A8", "#15803D", "#6D28D9", "#B45309", "#BE185D"]


def partner_cards(s):
    """Manufacturing partner cards from site.json 'partners' (initials as a logo tile)."""
    out = []
    for i, name in enumerate(s.get("partners", [])):
        initials = "".join(w[0] for w in name.split()[:2]).upper()
        out.append(f'<div class="partner-card reveal"><span class="monogram" style="--m:{PARTNER_COLORS[i % len(PARTNER_COLORS)]}">{esc(initials)}</span>'
                   f'<div><strong>{esc(name)}</strong><span>Manufacturing partner</span></div></div>')
    return "\n".join(out)


def ceo_photo(root):
    """Uses src/assets/img/ceo.jpg if the client has supplied a photo, else a monogram placeholder."""
    if (SRC / "assets" / "img" / "ceo.jpg").exists():
        return f'<img class="ceo-card__photo" src="{root}assets/img/ceo.jpg" alt="Muhammad Ahmad Javed, CEO of Biomerck Pharma" width="600" height="700">'
    return '<div class="ceo-card__photo ceo-card__photo--mono" role="img" aria-label="Photo of Muhammad Ahmad Javed (to be added)"><span>MAJ</span></div>'


def category_card(c, items, root):
    """Division card: name, division title, description, its medicines, tagline."""
    meds = "".join(
        f'<li><a href="{root}products/{p["slug"]}.html"><strong>{esc(p["name"])}</strong><span>{esc(p["generic"])}</span></a></li>'
        for p in items)
    return f'''<article class="division-card reveal" style="--area:{c['color']}">
  <div class="division-card__head">
    <span class="area-card__icon">{icon(c['icon'])}</span>
    <div><h3 class="division-card__name division-card__name--long">{esc(c['name'])}</h3><p class="division-card__title">Division</p></div>
  </div>
  <p class="division-card__desc">{esc(c['desc'])}</p>
  <ul class="division-card__meds">{meds}</ul>
  <div class="division-card__foot">
    <p class="division-card__tagline">{esc(c.get('tagline', ''))}</p>
    <a class="btn btn--sm division-card__btn" href="{root}products.html?category={c['id']}">View {len(items)} products {icon('arrow-right')}</a>
  </div>
</article>'''


def parse_page(text):
    m = re.match(r"\s*<!--meta\s*(\{.*?\})\s*-->\s*", text, re.S)
    if not m:
        raise ValueError("Page is missing its <!--meta {...} --> block")
    return json.loads(m.group(1)), text[m.end():]


def render(template, ctx):
    template = re.sub(r"\{\{icon:([a-z0-9-]+)\}\}", lambda m: icon(m.group(1)), template)
    for k, v in ctx.items():
        template = template.replace("{{" + k + "}}", str(v))
    left = re.findall(r"\{\{[A-Za-z_:-]+\}\}", template)
    if left:
        raise ValueError(f"Unreplaced tokens: {sorted(set(left))}")
    return template


def page_shell(meta, body, header, footer, root, out_path):
    canonical = SITE_URL + "/" + ("" if out_path == "index.html" else out_path)
    title = meta["title"] if meta.get("nav") == "home" else f"{meta['title']} | {BRAND}"
    nav = meta.get("nav", "")
    header = header.replace(f'data-nav="{nav}"', f'data-nav="{nav}" aria-current="page"') if nav else header
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(meta['description'])}">
{'<meta name="robots" content="noindex">' if meta.get("noindex") else f'<link rel="canonical" href="{canonical}">'}
<meta property="og:type" content="website">
<meta property="og:site_name" content="{BRAND}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(meta['description'])}">
<meta property="og:image" content="{SITE_URL}/assets/img/og-image.png">
<meta name="theme-color" content="#163F5E">
<link rel="icon" href="{root}assets/img/favicon.png" type="image/png">
<link rel="apple-touch-icon" href="{root}assets/img/favicon.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Lexend:wght@400;500;600;700&family=Source+Sans+3:wght@400;500;600;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{root}assets/css/styles.css">
</head>
<body data-page="{esc(nav)}">
<a class="skip-link" href="#main">Skip to content</a>
{header}
<main id="main">
{body}
</main>
{footer}
<script src="{root}assets/js/main.js" defer></script>
</body>
</html>
'''


def build():
    data, cats = load_data()
    products = data["products"]

    if OUT.exists():
        shutil.rmtree(OUT)
    shutil.copytree(SRC / "assets", OUT / "assets")
    for f in (SRC / "root").glob("*"):  # files served from the site root, e.g. .htaccess for Apache hosts
        shutil.copy2(f, OUT / f.name)

    # product pack illustrations
    img_dir = OUT / "assets" / "img" / "products"
    img_dir.mkdir(parents=True, exist_ok=True)
    for p in products:
        if not (img_dir / f"{p['slug']}.jpg").exists():  # real photos, made by tools/prepare_product_images.py
            raise FileNotFoundError(f"Missing product photo for {p['slug']}: run tools/prepare_product_images.py")

    header_t = (SRC / "partials" / "header.html").read_text(encoding="utf-8-sig")
    footer_t = (SRC / "partials" / "footer.html").read_text(encoding="utf-8-sig")
    counts = {c: sum(1 for p in products if p["category"] == c) for c in cats}

    featured = [p for p in products if p.get("featured")]
    hero = [next(p for p in products if p["slug"] == s) for s in ("mepnum", "zonactam", "tabozip")]

    site_data = load_site()
    topbar, footer_contact, contact_info = contact_parts(site_data)

    def make_ctx(root):
        return {
            "ROOT": root,
            "TOPBAR": topbar,
            "FOOTER_CONTACT": footer_contact,
            "FOOTER_COLS": "4" if footer_contact else "3",
            "CONTACT_INFO": contact_info,
            "CONTACT_LAYOUT": "" if contact_info else " contact-layout--single",
            "YEAR": date.today().year,
            "PRODUCT_COUNT": len(products),
            "CATEGORY_COUNT": len(cats),
            "FEATURED_PRODUCTS": "\n".join(product_card(p, cats, root) for p in featured[:6]),
            "CEO_PHOTO": ceo_photo(root),
            "NETWORK_MAP": network_map(),
            "PARTNER_CARDS": partner_cards(site_data),
            "PARTNER_LIST": ", ".join(site_data.get("partners", [])),
            "CITY_TOTAL": len(NETWORK),
            "NAV_DIVISIONS": "\n".join(
                f'<li><a href="{root}products.html?category={c["id"]}">{esc(c["name"])}<span>{counts[c["id"]]} products</span></a></li>'
                for c in data["categories"]),
            "FOOTER_DIVISIONS": "\n".join(
                f'<li><a href="{root}products.html?category={c["id"]}">{esc(c["division"])}</a></li>' for c in data["categories"]),
            "CATEGORY_CARDS": "\n".join(
                category_card(c, [p for p in products if p["category"] == c["id"]], root) for c in data["categories"]),
            "HERO_PACKS": "\n".join(
                f'<img class="hero-pack hero-pack--{i}" src="{root}assets/img/products/{p["slug"]}.jpg" alt="{esc(p["name"])} pack" width="1200" height="900">'
                for i, p in enumerate(hero, 1)),
            "PRODUCT_OPTIONS": "\n".join(f'<option value="{p["slug"]}">{esc(p["name"])} ({esc(p["generic"])})</option>' for p in products),
            "CATALOGUE": "\n".join(catalogue_card(p, cats, root) for p in products),
            "CATEGORY_FILTERS": category_filters(data["categories"], counts, len(products)),
        }

    def write(rel, meta, body):
        root = meta.get("root", "../" * rel.count("/"))  # 404 uses "/" so it works at any URL depth
        ctx = make_ctx(root)
        meta = {k: (render(v, ctx) if isinstance(v, str) else v) for k, v in meta.items()}
        out_html = page_shell(meta, render(body, ctx), render(header_t, ctx), render(footer_t, ctx), root, rel)
        dest = OUT / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(out_html, encoding="utf-8")
        built.append(rel)

    built = []
    for page in sorted((SRC / "pages").rglob("*.html")):
        rel = page.relative_to(SRC / "pages").as_posix()
        meta, body = parse_page(page.read_text(encoding="utf-8-sig"))
        write(rel, meta, body)

    # one detail page per product
    for i, p in enumerate(products):
        cat = cats[p["category"]]
        meta = {
            "title": f"{p['name']} ({p['generic']})",
            "description": f"{p['name']} ({p['generic']}) {p['form'].lower()}, {', '.join(p['strengths'])}: part of the {cat['division']} of Biomerck Pharma.",
            "nav": "products",
        }
        write(f"products/{p['slug']}.html", meta, product_page(p, cat, products, cats))

    # sitemap + robots (404 excluded)
    today = date.today().isoformat()
    urls = [b for b in built if b != "404.html"]
    sitemap = "".join(
        f"<url><loc>{SITE_URL}/{'' if u == 'index.html' else u}</loc><lastmod>{today}</lastmod></url>" for u in sorted(urls))
    (OUT / "sitemap.xml").write_text(
        f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{sitemap}</urlset>\n', encoding="utf-8")
    (OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {SITE_URL}/sitemap.xml\n", encoding="utf-8")

    print(f"Built {len(built)} page(s) and {len(products)} product images into {OUT}")
    for b in built:
        print("  -", b)


if __name__ == "__main__":
    build()
