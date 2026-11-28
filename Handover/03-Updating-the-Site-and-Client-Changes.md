# Updating the site and handling client changes

## 1. The client-change workflow
1. **Send the client** the live link and `Biomerck-Website-Content-Review.docx` (email below).
2. The client fills the **yellow "Your change" column** (and Part 5 for new things), then sends it back.
3. **Save the returned file** in this `Handover` folder, e.g. `Biomerck-Content-Review-CLIENT-2026-12-05.docx`.
4. **Tell Claude** (in a session opened on the `Biomerck-Pharma` folder):
   > Read Handover\03-Updating-the-Site-and-Client-Changes.md, then apply the client's changes from
   > Handover\Biomerck-Content-Review-CLIENT-2026-12-05.docx. Show me a summary before pushing live.
5. Claude applies the changes, rebuilds, checks, and shows you a summary. Then say **"push it"** and it's live in about a minute.
6. Claude then **makes a fresh Word document** (`python tools/export_content.py` + `node tools/make_content_doc.js`)
   so the next round starts from the updated text. The IDs may shift after changes.

### Email to send the client (copy and edit)
> **Subject:** Biomerck Pharma website: please review the content
>
> Hi [Name],
>
> The new Biomerck Pharma website is ready for your review:
> **https://biomerck-pharma-site.vercel.app**
>
> Attached is a document with all the text on the website, page by page. For anything you'd like changed,
> type the new wording in the yellow "Your change" column. Leave it empty if the text is fine. Each
> medicine has its own table, and there's space at the end for new content and photos.
>
> Please note that names, figures and medicine brands on the site are **placeholders** for now. Please
> replace them with your real details.
>
> Kindly send the document back by [date], along with your logo and any photos.
> We'll make the updates and share the refreshed link.
>
> Best regards,
> Iqra

---

## 2. Notes for Claude: where each piece of text lives
| Client changes… | Edit this file (in `src\` unless noted) |
|---|---|
| Top bar, menu, drop-down descriptions (`ALL-…` IDs) | `src/partials/header.html` |
| Footer (`ALL-…` IDs) | `src/partials/footer.html` |
| Any page text (`HOME-…`, `ABOUT-…`, `CON-…` etc.) | `src/pages/<page>.html`. Page codes: HOME=index, ABOUT=about, ORG=organogram, GROW=growth, ACH=achievements, PROJ=projects, DIST=distribution, PIPE=pipeline, CAT=products, PART=partners, CAR=careers, MEDIA=media, CON=contact, NF=404 |
| Browser tab title / Google description (`…-T`, `…-D`) | the `<!--meta {...} -->` block at the top of that page file |
| Medicines (`PRD-…`) and therapy areas (Part 3) | `src/data/products.json`. Featured-on-Home = `"featured": true` |
| Medicine page fixed wording (tabs, disclaimer, medinfo email) | `product_page()` in `build.py` |
| Growth chart numbers (GROW table rows) | `GROWTH` list in `build.py`. Also update the 4 number tiles in `growth.html` |
| Distribution map cities | `CITIES` in `build.py` |
| Events and gallery cards (MEDIA) | `EVENTS` and `GALLERY` in `build.py`. Real photos go in `src/assets/img/media/`; then change `events_html()`/`gallery_html()` to use them |
| Colours / fonts | top of `src/assets/css/styles.css` (`:root`) |
| Logo | `src/assets/img/favicon.svg` (header, footer and browser icon) |
| Contact emails/phones | header, footer, `contact.html`, `careers.html` (mailto links), `product_page()` in build.py |
| Live address (Google, share image) | `SITE_URL` in `build.py` |

### Steps for every update
1. Edit files in `src\` (or `build.py`). **Never edit `site\` by hand**, because the build overwrites it.
2. `python build.py` → `python check_links.py` (must say `broken: 0`).
3. Check visually at desktop and phone size, using the headless-Edge screenshot method in `SITE-PLAN.md`.
   Phone menus must still open full height.
4. `git add -A`, `git commit`, `git push` → Vercel deploys automatically. Check the live URL.
5. For GoDaddy or Hostinger hosting: also `python tools/make_upload_zip.py` and upload (see file 02).
6. Re-export the client document if the text changed.

### Reading the client's returned .docx
- `pandoc` and LibreOffice aren't installed. Read the file with Python: unzip it and parse `word/document.xml`,
  or `pip install python-docx`. Microsoft Word on this laptop can also export it to PDF (Word COM).
- Each row: **ID | Type | Current text | Your change**. Apply only rows with a change.
  "DELETE" means remove it. Questions or unclear requests: ask Iqra before changing.
- Part 4 product rows map to `products.json` fields. "Indications" are separated by `;`.

## 3. Important things to remember
- **PowerShell gotcha:** never edit these files with `Get-Content`/`Set-Content` (Windows PowerShell 5.1 garbles
  characters like · — …). Use the Edit tool or Python.
- **CSS gotcha:** don't put `backdrop-filter` on the header for phone sizes. It traps the slide-in menu.
- **Vercel Root Directory must stay `site`.**
- **Sample content to remove when the site becomes real:** yellow "sample" notes (search `sample-note`),
  the footer "Sample website" line, "(sample)" after leader titles, "(sample address)", `@biomerck.example`
  emails, `+92 (000) 000-0000` phones, `#` social links in the footer, and the contact form "Demo form" note.
- **Contact form** currently sends nothing (`main.js` shows a thank-you only). Connect it to GHL or Formspree before real use.
- **Medical/regulatory:** product text is general and has no specific doses on purpose. For a real company,
  their **regulatory or medical team must approve** all product content. Pakistan's drug regulator (DRAP) has rules on
  promoting prescription medicines to the public; the "for healthcare professionals" notices help with this.
- **Trademark:** check "Biomerck" with a lawyer before real use ("Merck" is a major pharma brand).
- **Accounts:** GitHub `iqrashafaqat786786-stack` · Vercel signed in with that GitHub · no passwords stored here.
