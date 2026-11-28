// Builds the client content-review Word document from tools/content.json.
// Run: node tools/make_content_doc.js   (after python tools/export_content.py)
const fs = require("fs");
const path = require("path");
const {
  Document, Packer, Paragraph, TextRun, Table, TableRow, TableCell, WidthType, ShadingType,
  HeadingLevel, AlignmentType, PageOrientation, Footer, PageNumber, ExternalHyperlink,
  LevelFormat, BorderStyle, PageBreak, TableOfContents,
} = require("docx");

const ROOT = path.resolve(__dirname, "..");
const data = JSON.parse(fs.readFileSync(path.join(ROOT, "tools", "content.json"), "utf8"));
const OUT = path.join(ROOT, "Handover", "Biomerck-Website-Content-Review.docx");

const FONT = "Arial";
const TEAL = "0E7490", INK = "134E4A", MUTED = "5B7572", SOFT = "E6F7F9", SECTION = "CDEFF3", LINE = "B9DCDD", YELLOW = "FFFBEA";
// Landscape A4: 16838 x 11906 twips; 0.7in margins
const MARGIN = 1000;
const CONTENT_W = 16838 - 2 * MARGIN; // 14838
const COLS = [1150, 2050, 6150, 5488]; // ID | Type | Current text | Your change
const PCOLS = [3000, 6150, 5688]; // product tables: Field | Current | Your change

const border = { style: BorderStyle.SINGLE, size: 4, color: LINE };
const borders = { top: border, bottom: border, left: border, right: border };
const pad = { top: 80, bottom: 80, left: 110, right: 110 };

const t = (text, o = {}) => new TextRun({ text, font: FONT, size: o.size || 19, bold: o.bold, italics: o.italics, color: o.color });
const p = (runs, o = {}) => new Paragraph({ children: Array.isArray(runs) ? runs : [runs], spacing: { after: o.after ?? 60, before: o.before ?? 0 }, alignment: o.align, keepNext: o.keepNext });

function cell(children, width, o = {}) {
  return new TableCell({
    borders, margins: pad, width: { size: width, type: WidthType.DXA },
    shading: o.fill ? { fill: o.fill, type: ShadingType.CLEAR, color: "auto" } : undefined,
    columnSpan: o.span, children: Array.isArray(children) ? children : [children],
  });
}

function headerRow(labels, widths) {
  return new TableRow({
    tableHeader: true,
    children: labels.map((l, i) => cell(p(t(l, { bold: true, color: "FFFFFF", size: 18 }), { after: 0 }), widths[i], { fill: TEAL })),
  });
}

function itemRow(it) {
  const current = [p(t(it.text, { size: 19, color: it.auto ? MUTED : "111111", italics: it.auto }), { after: it.target ? 30 : 0 })];
  if (it.target) current.push(p(t("→ " + it.target, { size: 16, italics: true, color: TEAL }), { after: 0 }));
  return new TableRow({
    cantSplit: true,
    children: [
      cell(p(t(it.id, { bold: true, size: 17, color: INK }), { after: 0 }), COLS[0]),
      cell(p(t(it.kind, { size: 17, color: MUTED }), { after: 0 }), COLS[1]),
      cell(current, COLS[2]),
      cell(p(t(it.auto ? "(no change here)" : "", { size: 17, color: MUTED, italics: true }), { after: 0 }), COLS[3], { fill: it.auto ? undefined : YELLOW }),
    ],
  });
}

function sectionRow(name) {
  return new TableRow({
    cantSplit: true,
    children: [cell(p(t("Section: " + name, { bold: true, size: 19, color: INK }), { after: 0 }), CONTENT_W, { fill: SECTION, span: 4 })],
  });
}

function itemsTable(sections, seo) {
  const rows = [headerRow(["ID", "Type", "Current text (what the website says now)", "Your change (leave empty to keep)"], COLS)];
  if (seo) {
    rows.push(sectionRow("Google & browser tab (not visible on the page itself)"));
    rows.push(itemRow({ id: seo.code + "-T", kind: "Browser tab / Google title", text: seo.title }));
    rows.push(itemRow({ id: seo.code + "-D", kind: "Google description", text: seo.description }));
  }
  for (const s of sections) {
    rows.push(sectionRow(s.name));
    for (const it of s.items) rows.push(itemRow(it));
  }
  return new Table({ width: { size: CONTENT_W, type: WidthType.DXA }, columnWidths: COLS, rows });
}

function productTable(pr) {
  const rows = [headerRow(["Field", "Current text", "Your change (leave empty to keep)"], PCOLS)];
  pr.fields.forEach(([k, v], i) => {
    const kn = i < pr.fields.length - 1; // keep the whole product table on one page
    rows.push(new TableRow({
      cantSplit: true,
      children: [
        cell(p(t(k, { bold: true, size: 18, color: INK }), { after: 0, keepNext: kn }), PCOLS[0], { fill: SOFT }),
        cell(p(t(v, { size: 19 }), { after: 0, keepNext: kn }), PCOLS[1]),
        cell(p(t("", { size: 19 }), { after: 0, keepNext: kn }), PCOLS[2], { fill: YELLOW }),
      ],
    }));
  });
  return new Table({ width: { size: CONTENT_W, type: WidthType.DXA }, columnWidths: PCOLS, rows });
}

function blankTable(headers, widths, n) {
  const rows = [headerRow(headers, widths)];
  for (let i = 0; i < n; i++) {
    rows.push(new TableRow({ children: widths.map((w) => cell(p(t(" "), { after: 160 }), w, { fill: YELLOW })) }));
  }
  return new Table({ width: { size: CONTENT_W, type: WidthType.DXA }, columnWidths: widths, rows });
}

const link = (url, text) => new ExternalHyperlink({ link: url, children: [new TextRun({ text: text || url, style: "Hyperlink", font: FONT, size: 19 })] });
const bullet = (runs) => new Paragraph({ numbering: { reference: "bullets", level: 0 }, children: Array.isArray(runs) ? runs : [runs], spacing: { after: 50 } });
const num = (runs) => new Paragraph({ numbering: { reference: "steps", level: 0 }, children: Array.isArray(runs) ? runs : [runs], spacing: { after: 70 } });
const H1 = (text, pageBreak = true) => new Paragraph({ heading: HeadingLevel.HEADING_1, pageBreakBefore: pageBreak, children: [new TextRun(text)] });
const H2 = (text) => new Paragraph({ heading: HeadingLevel.HEADING_2, children: [new TextRun(text)] });

const today = new Date().toLocaleDateString("en-GB", { day: "numeric", month: "long", year: "numeric" });
const children = [];

// ---------- cover + instructions ----------
children.push(new Paragraph({ heading: HeadingLevel.TITLE, children: [new TextRun("Biomerck Pharma website: content review")] }));
children.push(p([t("Live website: ", { bold: true }), link(data.live)]));
children.push(p([t("Prepared: ", { bold: true }), t(today), t("     Reviewed by (name): ", { bold: true }), t("______________________     "), t("Date returned: ", { bold: true }), t("______________")], { after: 200 }));

children.push(H2("How to use this document"));
children.push(num([t("Open the live website next to this document. Every table below follows the website page by page, top to bottom.")]));
children.push(num([t("Each row is one piece of text on the website. If you want it changed, type the new wording in the yellow "), t("Your change", { bold: true }), t(" column. If it is fine, leave the yellow cell empty.")]));
children.push(num([t("To remove something, write "), t("DELETE", { bold: true }), t(". To move it, describe where it should go.")]));
children.push(num([t("Buttons (CTAs) show where they lead in small blue text (→ goes to …). If a button should go somewhere else, say so.")]));
children.push(num([t("Please give "), t("real figures", { bold: true }), t(" (years, team size, partners, sales) and "), t("real contact details", { bold: true }), t(". Everything on the site now is sample content.")]));
children.push(num([t("Each medicine has its own table in Part 4. Medicine boxes, therapy-area cards and product lists update automatically from those tables.")]));
children.push(num([t("Anything new (new sections, pages, medicines or photos): use Part 5 at the end.")]));
children.push(num([t("Please quote the "), t("ID", { bold: true }), t(" (e.g. HOME-02) if you send changes by email or WhatsApp instead of in this document.")]));
children.push(num([t("Save the document and send it back. Changes go live once they're done.")], { after: 200 }));

children.push(H2("What's in this document"));
children.push(bullet(t("Part 1: things shown on every page (top bar, menu, footer)")));
children.push(bullet(t(`Part 2: the ${data.pages.length} main pages, section by section`)));
children.push(bullet(t(`Part 3: the ${data.areas.length} therapy areas`)));
children.push(bullet(t(`Part 4: the ${data.products.length} medicines (one table each)`)));
children.push(bullet(t("Part 5: new content, photos and anything else")));

// ---------- part 1 ----------
children.push(H1("Part 1: shown on every page"));
children.push(p(t("Change these once and they change on all pages.", { color: MUTED })));
children.push(itemsTable(data.shared));

// ---------- part 2 ----------
children.push(H1("Part 2: pages"));
children.push(p(t("Each page starts with its address. The first two rows are what appears in the browser tab and in Google results.", { color: MUTED })));
data.pages.forEach((pg, i) => {
  children.push(new Paragraph({ heading: HeadingLevel.HEADING_2, pageBreakBefore: i > 0, children: [new TextRun(`${pg.name}`)] }));
  children.push(p([t("Page address: ", { bold: true, size: 18 }), link(pg.url)], { after: 120 }));
  children.push(itemsTable(pg.sections, pg));
});

// ---------- part 3 ----------
children.push(H1("Part 3: therapy areas"));
children.push(p(t("These names and descriptions appear on the Home page cards, the product filters and every medicine page.", { color: MUTED })));
{
  const W = [3400, 2300, 5000, 4138];
  const rows = [headerRow(["Area name", "Short name (on buttons)", "Description", "Your change"], W)];
  data.areas.forEach((a) => rows.push(new TableRow({
    cantSplit: true,
    children: [cell(p(t(a.name, { bold: true, size: 19 }), { after: 0 }), W[0]), cell(p(t(a.short, { size: 19 }), { after: 0 }), W[1]),
      cell(p(t(a.desc, { size: 19 }), { after: 0 }), W[2]), cell(p(t(""), { after: 0 }), W[3], { fill: YELLOW })],
  })));
  children.push(new Table({ width: { size: CONTENT_W, type: WidthType.DXA }, columnWidths: W, rows }));
}

// ---------- part 4 ----------
children.push(H1("Part 4: medicines"));
children.push(p(t("One table per medicine. Each medicine has its own page on the website (address shown). Brand names are currently invented samples.", { color: MUTED })));
data.products.forEach((pr, i) => {
  const name = pr.fields[0][1];
  children.push(new Paragraph({ heading: HeadingLevel.HEADING_2, spacing: { before: i > 0 ? 360 : 200, after: 80 }, children: [new TextRun(`${pr.id}  ${name}`)] }));
  children.push(p([t("Page address: ", { bold: true, size: 18 }), link(pr.url)], { after: 120, keepNext: true }));
  children.push(productTable(pr));
});

// ---------- part 5 ----------
children.push(H1("Part 5: new content and other requests"));
children.push(H2("New sections, pages or medicines"));
children.push(blankTable(["Page (or 'new page')", "What to add, and where", "The text / details"], [3000, 5000, 6838], 6));
children.push(H2("Photos, logo and files to send us"));
children.push(p(t("Please send these as separate files (by email or a Google Drive link). Tick what you're sending.", { color: MUTED })));
[
  "Company logo (PNG or SVG, ideally with a transparent background)",
  "Real product pack photos (front of each box, plain background)",
  "Leadership photos for the About page (CEO and MD)",
  "Event and team photos for the Media page (with a caption and date for each)",
  "Real office addresses, phone numbers and emails (Head office and regional offices)",
  "Social media links (Facebook, LinkedIn, Instagram)",
  "Real partner company names (and their logos, if allowed)",
  "Real job openings (or tell us to remove the job list)",
  "Where contact-form messages should go (email address or CRM)",
  "The website's domain name, if you already own one (e.g. biomerckpharma.com)",
].forEach((x) => children.push(new Paragraph({ indent: { left: 300 }, spacing: { after: 60 }, children: [t("☐   " + x)] })));
children.push(H2("Anything else"));
children.push(blankTable(["Your note"], [CONTENT_W], 5));

const doc = new Document({
  creator: "Iqra Shafaqat",
  title: "Biomerck Pharma website: content review",
  styles: {
    default: { document: { run: { font: FONT, size: 19 } } },
    paragraphStyles: [
      { id: "Title", name: "Title", basedOn: "Normal", next: "Normal", run: { font: FONT, size: 44, bold: true, color: INK }, paragraph: { spacing: { before: 0, after: 160 }, keepNext: true } },
      { id: "Heading1", name: "Heading 1", basedOn: "Normal", next: "Normal", quickFormat: true, run: { font: FONT, size: 34, bold: true, color: TEAL }, paragraph: { spacing: { before: 0, after: 140 }, keepNext: true, outlineLevel: 0 } },
      { id: "Heading2", name: "Heading 2", basedOn: "Normal", next: "Normal", quickFormat: true, run: { font: FONT, size: 26, bold: true, color: INK }, paragraph: { spacing: { before: 200, after: 80 }, keepNext: true, outlineLevel: 1 } },
    ],
  },
  numbering: {
    config: [
      { reference: "bullets", levels: [{ level: 0, format: LevelFormat.BULLET, text: "•", alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 540, hanging: 270 } } } }] },
      { reference: "steps", levels: [{ level: 0, format: LevelFormat.DECIMAL, text: "%1.", alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 540, hanging: 330 } } } }] },
    ],
  },
  sections: [{
    properties: { page: { size: { width: 11906, height: 16838, orientation: PageOrientation.LANDSCAPE }, margin: { top: 900, bottom: 900, left: MARGIN, right: MARGIN } } },
    footers: { default: new Footer({ children: [new Paragraph({ alignment: AlignmentType.RIGHT, children: [
      new TextRun({ text: "Biomerck Pharma: website content review   ·   page ", font: FONT, size: 16, color: MUTED }),
      new TextRun({ children: [PageNumber.CURRENT], font: FONT, size: 16, color: MUTED }),
      new TextRun({ text: " of ", font: FONT, size: 16, color: MUTED }),
      new TextRun({ children: [PageNumber.TOTAL_PAGES], font: FONT, size: 16, color: MUTED }),
    ] })] }) },
    children,
  }],
});

Packer.toBuffer(doc).then((buf) => {
  fs.mkdirSync(path.dirname(OUT), { recursive: true });
  fs.writeFileSync(OUT, buf);
  console.log("Wrote " + OUT + " (" + Math.round(buf.length / 1024) + " KB)");
});
