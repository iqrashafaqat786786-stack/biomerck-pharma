# What we built, and how it's live

## The brief
Iqra asked for a better, mobile-friendly redesign of **biocare.com.pk**, with every page type it
has, under the new name **Biomerck Pharma**. We agreed it would be a **client sample/demo**:
- Same kinds of pages as the reference site, all redesigned.
- **All content is invented:** company history, leaders (Dr. Ayesha Rahim, CEO; Kamran Siddiq, MD),
  figures, projects, partners, addresses and the 24 medicine brand names.
  Nothing factual was copied from Biocare.
- Small yellow "sample" notes on the site, and a footer line, say the content is fictional.

## What the reference site had wrong (and what we fixed)
| Biocare (old) | Biomerck (new) |
|---|---|
| 2013-era code (jQuery 1.9) | Modern hand-written HTML/CSS/JS, fast, no heavy libraries |
| Phone menu was a plain drop-down box; the top banner showed blank | Proper slide-in phone menu, designed for 375px phones first |
| Spam text injected on the Contact page (signs of a hack) | Clean static site: no database, no admin panel, nothing to hack |
| 2 broken menu links; broken email link | 0 broken links (all 1,994 links and images checked) |
| Same page title everywhere (bad for Google) | Unique title and description on every page, plus sitemap.xml, robots.txt and a share image |
| Org chart and sales chart were flat pictures | Real HTML org chart; interactive bar chart with a table view |
| No search for products | Catalogue with search, therapy-area filters and Injectable/Oral switch |

## The pages (38 in total)
- **Home:** banner with product boxes, key numbers, 9 therapy areas, about intro, featured medicines, strengths, distribution regions, partner strip, contact call-to-action
- **About Us:** story timeline, leadership messages, mission/vision/goal, objectives, ethics and strengths (with an in-page menu)
- **Company:** Organogram · Growth Trend (chart) · Achievements · Major Projects (table) · Distribution Network (coverage map) · Future Pipeline
- **Products:** catalogue page + **24 medicine pages** (tabs: Indications, Dosage, Availability, Storage; disclaimer; related medicines)
- **Partners · Careers · Media** (events + gallery with lightbox) **· Contact** (form + offices) **· 404** (page not found)

## Design
"Clinical Teal" style from the **UI UX Pro Max** skill (healthcare: accessible and trustworthy):
- **Colours:** teal `#0E7490`, cyan accents and green buttons `#15803D`. Change them at the top of `src/assets/css/styles.css`.
- **Fonts:** Lexend (headings) and Source Sans 3 (text), from Google Fonts.
- **Accessibility:** good text contrast, visible keyboard focus, 44px tap targets, reduced motion respected, skip link.
- **Pictures:** medicine boxes are drawn in code, coloured by therapy area. The event and gallery pictures
  are **placeholder illustrations** to replace with real photos.

## How the code is organised
```
Biomerck-Pharma\
  src\            ← EDIT HERE (the source)
    pages\        one file per page (index.html, about.html, …)
    partials\     header.html + footer.html (shared on every page)
    data\         products.json: all 24 medicines + 9 therapy areas
    assets\       styles.css, main.js, images
    root\         .htaccess (only used on GoDaddy/Hostinger)
  build.py        puts src\ together into site\  (also holds chart, map, events, gallery data)
  site\           ← THE FINISHED WEBSITE (generated; never edit by hand)
  tools\          export_content.py + make_content_doc.js (make the client Word doc),
                  make_upload_zip.py (ZIP for manual hosting)
  check_links.py  checks every link and image
  SITE-PLAN.md    full build log and decisions
  Handover\       this folder
```
Rebuild after any change: `python build.py`, then `python check_links.py`.

## How it's deployed (current setup)
1. The code is in GitHub: **iqrashafaqat786786-stack/biomerck-pharma**, branch `main`.
2. Vercel (signed in with Iqra's GitHub) imported that repository as the project **biomerck-pharma-site**:
   - **Framework Preset:** Other
   - **Root Directory:** `site` ← important; without it Vercel shows a 404
3. **Every push to `main` goes live automatically** in about a minute. No clicking in Vercel needed.
4. Live address: **https://biomerck-pharma-site.vercel.app**. This address is also in `build.py` (`SITE_URL`)
   for Google and the share links. Change it there if a custom domain is added.

## Checks done before and after going live
- 38 pages: unique titles and descriptions, one main heading each, alt text on images.
- No sideways scrolling at phone width; no browser errors; 0 broken links.
- Live site: all pages load; real 404 page; sitemap, robots and share image served.
- **Live-only bug found and fixed:** the phone menu was squashed inside the header (caused by the header's
  frosted-glass effect). The fix is commit `4793a04`.

## Not done yet
- **Contact form is a demo.** It checks the fields and shows "thank you" but sends nothing.
  Next step: connect it to GoHighLevel (or Formspree) so messages arrive.
- Placeholder illustrations instead of real photos.
- No custom domain yet (see file 02).
